"""
FastAPI Backend for Generative AI Knowledge Assistant

This module provides the REST API endpoints for the AI assistant,
including query processing, data management, and analytics.
"""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from pathlib import Path
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field
import uvicorn

from backend.core.ai_assistant import AIAssistant, create_assistant, validate_query
from backend.core.data_processor import DataProcessor, create_data_processor, validate_data
from backend.models.schemas import (
    QueryRequest, QueryResponse, DataSourceRequest, 
    ProcessingRequest, ProcessingResponse, AnalyticsResponse
)
from backend.services.analytics import AnalyticsService
from backend.services.cache import CacheService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global services
ai_assistant: Optional[AIAssistant] = None
data_processor: Optional[DataProcessor] = None
analytics_service: Optional[AnalyticsService] = None
cache_service: Optional[CacheService] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global ai_assistant, data_processor, analytics_service, cache_service
    
    # Initialize services
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY environment variable is required")
    
    logger.info("Initializing AI services...")
    ai_assistant = await create_assistant(openai_api_key)
    data_processor = await create_data_processor(openai_api_key)
    analytics_service = AnalyticsService()
    cache_service = CacheService()
    
    logger.info("Services initialized successfully")
    
    yield
    
    # Cleanup
    logger.info("Shutting down services...")

# Create FastAPI app
app = FastAPI(
    title="Generative AI Knowledge Assistant API",
    description="API for AI-powered knowledge assistant with MCP integration",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get AI assistant
async def get_ai_assistant() -> AIAssistant:
    if ai_assistant is None:
        raise HTTPException(status_code=503, detail="AI assistant not initialized")
    return ai_assistant

# Dependency to get data processor
async def get_data_processor() -> DataProcessor:
    if data_processor is None:
        raise HTTPException(status_code=503, detail="Data processor not initialized")
    return data_processor

# Dependency to get analytics service
async def get_analytics_service() -> AnalyticsService:
    if analytics_service is None:
        raise HTTPException(status_code=503, detail="Analytics service not initialized")
    return analytics_service

# Dependency to get cache service
async def get_cache_service() -> CacheService:
    if cache_service is None:
        raise HTTPException(status_code=503, detail="Cache service not initialized")
    return cache_service

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Generative AI Knowledge Assistant API",
        "version": "1.0.0",
        "status": "running",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "services": {
            "ai_assistant": ai_assistant is not None,
            "data_processor": data_processor is not None,
            "analytics_service": analytics_service is not None,
            "cache_service": cache_service is not None
        },
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/query", response_model=QueryResponse)
async def process_query(
    request: QueryRequest,
    background_tasks: BackgroundTasks,
    assistant: AIAssistant = Depends(get_ai_assistant),
    analytics: AnalyticsService = Depends(get_analytics_service),
    cache: CacheService = Depends(get_cache_service)
):
    """Process a user query and return AI-generated response."""
    try:
        # Validate query
        is_valid, error_msg = validate_query(request.query)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Check cache first
        cache_key = f"query:{hash(request.query)}:{hash(str(request.sources))}"
        cached_result = await cache.get(cache_key)
        if cached_result:
            logger.info("Returning cached query result")
            return QueryResponse(**cached_result)
        
        # Process query
        logger.info(f"Processing query: {request.query[:100]}...")
        result = await assistant.process_query(
            query=request.query,
            sources=request.sources
        )
        
        # Create response
        response = QueryResponse(
            query=result['query'],
            answer=result['response'],
            sources_used=result['sources_used'],
            confidence=0.85,  # Could be calculated based on context quality
            processing_time=result['processing_time'],
            metadata={
                'query_analysis': result['query_analysis'],
                'timestamp': result['timestamp']
            }
        )
        
        # Cache result
        await cache.set(cache_key, response.dict(), ttl=3600)
        
        # Log analytics
        background_tasks.add_task(
            analytics.log_query,
            query=request.query,
            sources=request.sources,
            processing_time=result['processing_time'],
            success=True
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Query processing error: {e}")
        
        # Log failed query
        background_tasks.add_task(
            analytics.log_query,
            query=request.query,
            sources=request.sources,
            processing_time=0,
            success=False,
            error=str(e)
        )
        
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")

@app.post("/api/process-data", response_model=ProcessingResponse)
async def process_data(
    request: ProcessingRequest,
    background_tasks: BackgroundTasks,
    processor: DataProcessor = Depends(get_data_processor),
    analytics: AnalyticsService = Depends(get_analytics_service)
):
    """Process unstructured data and generate insights."""
    try:
        # Validate data
        is_valid, error_msg = validate_data(request.data, request.data_type)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Process data
        logger.info(f"Processing {request.data_type} data...")
        result = await processor.process_unstructured_data(
            data=request.data,
            data_type=request.data_type
        )
        
        if not result.success:
            raise HTTPException(status_code=500, detail=result.error)
        
        # Generate report if requested
        report = None
        if request.generate_report:
            report = await processor.generate_report(
                processed_data=result.data,
                report_type=request.report_type
            )
        
        # Create response
        response = ProcessingResponse(
            success=True,
            processed_data=result.data,
            metadata=result.metadata,
            report=report,
            processing_time=result.metadata.get('processing_time', 0)
        )
        
        # Log analytics
        background_tasks.add_task(
            analytics.log_data_processing,
            data_type=request.data_type,
            success=True,
            processing_time=response.processing_time
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Data processing error: {e}")
        
        # Log failed processing
        background_tasks.add_task(
            analytics.log_data_processing,
            data_type=request.data_type,
            success=False,
            error=str(e)
        )
        
        raise HTTPException(status_code=500, detail=f"Data processing failed: {str(e)}")

@app.get("/api/sources")
async def list_data_sources():
    """List available data sources."""
    try:
        # This would typically query the MCP server
        # For now, return mock data
        sources = [
            {
                "name": "sample_files",
                "type": "file",
                "description": "Sample text files and documents",
                "status": "connected"
            },
            {
                "name": "sample_db",
                "type": "database",
                "description": "Sample SQLite database",
                "status": "connected"
            }
        ]
        
        return {"sources": sources}
        
    except Exception as e:
        logger.error(f"Error listing sources: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list sources: {str(e)}")

@app.post("/api/sources")
async def register_data_source(
    request: DataSourceRequest,
    background_tasks: BackgroundTasks,
    analytics: AnalyticsService = Depends(get_analytics_service)
):
    """Register a new data source."""
    try:
        # This would typically register with the MCP server
        # For now, return success
        logger.info(f"Registering data source: {request.name}")
        
        # Log analytics
        background_tasks.add_task(
            analytics.log_source_registration,
            source_name=request.name,
            source_type=request.source_type,
            success=True
        )
        
        return {
            "message": f"Data source '{request.name}' registered successfully",
            "source": {
                "name": request.name,
                "type": request.source_type,
                "status": "registered"
            }
        }
        
    except Exception as e:
        logger.error(f"Error registering source: {e}")
        
        # Log failed registration
        background_tasks.add_task(
            analytics.log_source_registration,
            source_name=request.name,
            source_type=request.source_type,
            success=False,
            error=str(e)
        )
        
        raise HTTPException(status_code=500, detail=f"Failed to register source: {str(e)}")

@app.get("/api/analytics", response_model=AnalyticsResponse)
async def get_analytics(
    analytics: AnalyticsService = Depends(get_analytics_service)
):
    """Get usage analytics and metrics."""
    try:
        metrics = await analytics.get_metrics()
        return AnalyticsResponse(**metrics)
        
    except Exception as e:
        logger.error(f"Error getting analytics: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get analytics: {str(e)}")

@app.get("/api/conversation-history")
async def get_conversation_history(
    assistant: AIAssistant = Depends(get_ai_assistant)
):
    """Get conversation history."""
    try:
        history = assistant.get_conversation_history()
        return {"history": history}
        
    except Exception as e:
        logger.error(f"Error getting conversation history: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get conversation history: {str(e)}")

@app.delete("/api/conversation-history")
async def clear_conversation_history(
    assistant: AIAssistant = Depends(get_ai_assistant)
):
    """Clear conversation history."""
    try:
        assistant.clear_memory()
        return {"message": "Conversation history cleared successfully"}
        
    except Exception as e:
        logger.error(f"Error clearing conversation history: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to clear conversation history: {str(e)}")

@app.get("/api/export/{export_type}")
async def export_data(
    export_type: str,
    analytics: AnalyticsService = Depends(get_analytics_service)
):
    """Export data in various formats."""
    try:
        if export_type == "analytics":
            data = await analytics.export_analytics()
            return JSONResponse(
                content=data,
                headers={"Content-Disposition": "attachment; filename=analytics.json"}
            )
        elif export_type == "conversations":
            # This would export conversation data
            return {"message": "Conversation export not implemented yet"}
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported export type: {export_type}")
            
    except Exception as e:
        logger.error(f"Error exporting data: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to export data: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
