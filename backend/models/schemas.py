"""
Pydantic models and schemas for the API
"""

from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    """Request model for query processing."""
    query: str = Field(..., description="User query", min_length=1, max_length=1000)
    sources: Optional[List[str]] = Field(None, description="Data sources to query")
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")

class QueryResponse(BaseModel):
    """Response model for query processing."""
    query: str
    answer: str
    sources_used: List[str]
    confidence: float = Field(..., ge=0.0, le=1.0)
    processing_time: float
    metadata: Optional[Dict[str, Any]] = None

class DataSourceRequest(BaseModel):
    """Request model for data source registration."""
    name: str = Field(..., description="Unique name for the data source")
    source_type: str = Field(..., description="Type of data source (file, database, api)")
    config: Dict[str, Any] = Field(..., description="Configuration for the data source")

class ProcessingRequest(BaseModel):
    """Request model for data processing."""
    data: Union[str, Dict[str, Any], List[Any]] = Field(..., description="Data to process")
    data_type: str = Field(..., description="Type of data (text, json, csv)")
    generate_report: bool = Field(False, description="Whether to generate a report")
    report_type: str = Field("summary", description="Type of report to generate")

class ProcessingResponse(BaseModel):
    """Response model for data processing."""
    success: bool
    processed_data: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    report: Optional[str] = None
    processing_time: float
    error: Optional[str] = None

class AnalyticsResponse(BaseModel):
    """Response model for analytics."""
    total_queries: int
    successful_queries: int
    failed_queries: int
    average_processing_time: float
    most_used_sources: List[Dict[str, Any]]
    query_trends: List[Dict[str, Any]]
    timestamp: datetime

class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
