"""
AI Assistant Core Module

This module implements the LLM-powered AI assistant with context-aware
query processing and multi-source data integration.
"""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
import openai
from langchain.llms import OpenAI
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory
from langchain.schema import BaseMessage, HumanMessage, AIMessage
import httpx

logger = logging.getLogger(__name__)

class ContextManager:
    """Manages context from multiple data sources."""
    
    def __init__(self):
        self.context_cache = {}
        self.cache_ttl = 3600  # 1 hour
        
    async def get_context(self, query: str, sources: List[str]) -> Dict[str, Any]:
        """Get relevant context from specified sources."""
        context = {
            'query': query,
            'sources': sources,
            'data': {},
            'timestamp': datetime.now().isoformat()
        }
        
        for source in sources:
            try:
                # Query MCP server for data
                source_data = await self._query_mcp_source(source, query)
                context['data'][source] = source_data
            except Exception as e:
                logger.error(f"Error getting context from {source}: {e}")
                context['data'][source] = f"Error: {str(e)}"
        
        return context
    
    async def _query_mcp_source(self, source: str, query: str) -> str:
        """Query MCP server for data from a specific source."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "http://localhost:8001/mcp/query",
                    json={
                        "source_name": source,
                        "query": query,
                        "limit": 10
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json().get('data', 'No data found')
        except Exception as e:
            logger.error(f"MCP query failed for {source}: {e}")
            return f"Query failed: {str(e)}"

class QueryProcessor:
    """Processes and analyzes user queries."""
    
    def __init__(self):
        self.intent_patterns = {
            'search': ['find', 'search', 'look for', 'locate', 'where is'],
            'summarize': ['summarize', 'summary', 'overview', 'brief'],
            'analyze': ['analyze', 'analysis', 'examine', 'evaluate'],
            'compare': ['compare', 'contrast', 'difference', 'similar'],
            'generate': ['generate', 'create', 'make', 'produce', 'write']
        }
    
    def analyze_query(self, query: str) -> Dict[str, Any]:
        """Analyze query to determine intent and requirements."""
        query_lower = query.lower()
        
        intent = 'general'
        for intent_type, patterns in self.intent_patterns.items():
            if any(pattern in query_lower for pattern in patterns):
                intent = intent_type
                break
        
        # Extract entities and keywords
        keywords = self._extract_keywords(query)
        
        return {
            'intent': intent,
            'keywords': keywords,
            'complexity': self._assess_complexity(query),
            'requires_context': intent in ['analyze', 'compare', 'summarize']
        }
    
    def _extract_keywords(self, query: str) -> List[str]:
        """Extract important keywords from query."""
        # Simple keyword extraction - can be enhanced with NLP
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        words = query.lower().split()
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        return keywords[:10]  # Limit to top 10 keywords
    
    def _assess_complexity(self, query: str) -> str:
        """Assess query complexity."""
        word_count = len(query.split())
        if word_count < 5:
            return 'simple'
        elif word_count < 15:
            return 'medium'
        else:
            return 'complex'

class AIAssistant:
    """Main AI Assistant class."""
    
    def __init__(self, openai_api_key: str):
        self.openai_client = openai.OpenAI(api_key=openai_api_key)
        self.context_manager = ContextManager()
        self.query_processor = QueryProcessor()
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        # Initialize prompt templates
        self.prompts = {
            'general': PromptTemplate(
                input_variables=["query", "context", "chat_history"],
                template="""
You are a helpful AI assistant with access to multiple data sources. 
Use the provided context to answer the user's query accurately and comprehensively.

Context from data sources:
{context}

Chat History:
{chat_history}

User Query: {query}

Please provide a detailed, accurate response based on the available context. 
If the context doesn't contain enough information, say so and suggest what additional information might be helpful.
                """
            ),
            'summarize': PromptTemplate(
                input_variables=["query", "context", "chat_history"],
                template="""
You are an expert at summarizing information from multiple sources.

Context from data sources:
{context}

Chat History:
{chat_history}

User Query: {query}

Please provide a comprehensive summary that:
1. Captures the key points from all relevant sources
2. Organizes information logically
3. Highlights important insights
4. Maintains accuracy and objectivity
                """
            ),
            'analyze': PromptTemplate(
                input_variables=["query", "context", "chat_history"],
                template="""
You are a data analyst with expertise in interpreting and analyzing information.

Context from data sources:
{context}

Chat History:
{chat_history}

User Query: {query}

Please provide a thorough analysis that:
1. Identifies patterns and trends
2. Provides insights and interpretations
3. Supports conclusions with evidence
4. Suggests implications or recommendations
                """
            )
        }
    
    async def process_query(self, query: str, sources: Optional[List[str]] = None) -> Dict[str, Any]:
        """Process a user query and generate response."""
        start_time = datetime.now()
        
        # Analyze query
        query_analysis = self.query_processor.analyze_query(query)
        
        # Get context if needed
        context_data = {}
        if query_analysis['requires_context'] and sources:
            context_data = await self.context_manager.get_context(query, sources)
        
        # Generate response
        response = await self._generate_response(query, context_data, query_analysis)
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        return {
            'query': query,
            'response': response,
            'sources_used': sources or [],
            'query_analysis': query_analysis,
            'context_data': context_data,
            'processing_time': processing_time,
            'timestamp': datetime.now().isoformat()
        }
    
    async def _generate_response(self, query: str, context_data: Dict[str, Any], query_analysis: Dict[str, Any]) -> str:
        """Generate AI response using appropriate prompt template."""
        intent = query_analysis['intent']
        
        # Format context for prompt
        context_text = self._format_context(context_data)
        
        # Get chat history
        chat_history = self.memory.chat_memory.messages[-5:] if self.memory.chat_memory.messages else []
        chat_text = "\n".join([f"{msg.__class__.__name__}: {msg.content}" for msg in chat_history])
        
        # Select appropriate prompt template
        prompt_template = self.prompts.get(intent, self.prompts['general'])
        
        # Format prompt
        formatted_prompt = prompt_template.format(
            query=query,
            context=context_text,
            chat_history=chat_text
        )
        
        try:
            # Generate response using OpenAI
            response = await self._call_openai(formatted_prompt)
            
            # Update memory
            self.memory.chat_memory.add_user_message(query)
            self.memory.chat_memory.add_ai_message(response)
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return f"I apologize, but I encountered an error while processing your query: {str(e)}"
    
    def _format_context(self, context_data: Dict[str, Any]) -> str:
        """Format context data for prompt."""
        if not context_data or not context_data.get('data'):
            return "No additional context available."
        
        formatted_context = []
        for source, data in context_data['data'].items():
            formatted_context.append(f"Source: {source}\n{data}\n")
        
        return "\n".join(formatted_context)
    
    async def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API to generate response."""
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant with access to multiple data sources."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise
    
    async def generate_summary(self, data: Dict[str, Any], summary_type: str = "general") -> str:
        """Generate summary of data."""
        summary_prompts = {
            "general": "Provide a comprehensive summary of the following data:",
            "insights": "Extract key insights and patterns from the following data:",
            "recommendations": "Based on the following data, provide actionable recommendations:"
        }
        
        prompt = summary_prompts.get(summary_type, summary_prompts["general"])
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an expert at analyzing and summarizing data."},
                    {"role": "user", "content": f"{prompt}\n\n{json.dumps(data, indent=2)}"}
                ],
                max_tokens=1500,
                temperature=0.5
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return f"Error generating summary: {str(e)}"
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get conversation history."""
        history = []
        for message in self.memory.chat_memory.messages:
            history.append({
                "type": message.__class__.__name__.lower().replace("message", ""),
                "content": message.content,
                "timestamp": datetime.now().isoformat()
            })
        return history
    
    def clear_memory(self):
        """Clear conversation memory."""
        self.memory.clear()

# Utility functions
async def create_assistant(openai_api_key: str) -> AIAssistant:
    """Create and initialize AI assistant."""
    return AIAssistant(openai_api_key)

def validate_query(query: str) -> Tuple[bool, str]:
    """Validate user query."""
    if not query or not query.strip():
        return False, "Query cannot be empty"
    
    if len(query) > 1000:
        return False, "Query too long (max 1000 characters)"
    
    return True, "Valid query"
