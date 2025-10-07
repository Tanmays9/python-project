"""
MCP Server for Generative AI Knowledge Assistant

This module implements a Model Context Protocol server that provides
tools for integrating multiple data sources including files, databases,
and APIs.
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional, Union
from pathlib import Path
import sqlite3
import pandas as pd
import httpx
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    Resource,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    LoggingLevel
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize MCP server
server = Server("genai-knowledge-assistant")

class DataSourceManager:
    """Manages different data sources and their integration."""
    
    def __init__(self):
        self.sources = {}
        self.cache = {}
        
    async def register_source(self, name: str, source_type: str, config: Dict[str, Any]):
        """Register a new data source."""
        self.sources[name] = {
            'type': source_type,
            'config': config,
            'connected': False
        }
        
    async def connect_source(self, name: str) -> bool:
        """Connect to a data source."""
        if name not in self.sources:
            return False
            
        source = self.sources[name]
        try:
            if source['type'] == 'file':
                # File source - just verify path exists
                path = Path(source['config']['path'])
                source['connected'] = path.exists()
            elif source['type'] == 'database':
                # Database source - test connection
                conn_str = source['config']['connection_string']
                conn = sqlite3.connect(conn_str)
                conn.close()
                source['connected'] = True
            elif source['type'] == 'api':
                # API source - test endpoint
                async with httpx.AsyncClient() as client:
                    response = await client.get(source['config']['base_url'])
                    source['connected'] = response.status_code == 200
                    
            return source['connected']
        except Exception as e:
            logger.error(f"Failed to connect to source {name}: {e}")
            source['connected'] = False
            return False

# Global data source manager
data_manager = DataSourceManager()

@server.list_tools()
async def list_tools() -> List[Tool]:
    """List available MCP tools."""
    return [
        Tool(
            name="query_data_source",
            description="Query data from a specific data source",
            inputSchema={
                "type": "object",
                "properties": {
                    "source_name": {
                        "type": "string",
                        "description": "Name of the data source to query"
                    },
                    "query": {
                        "type": "string",
                        "description": "Query string or search term"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results to return",
                        "default": 10
                    }
                },
                "required": ["source_name", "query"]
            }
        ),
        Tool(
            name="search_across_sources",
            description="Search across multiple data sources simultaneously",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query"
                    },
                    "sources": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of source names to search"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum results per source",
                        "default": 5
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="get_data_summary",
            description="Get a summary of available data sources and their content",
            inputSchema={
                "type": "object",
                "properties": {
                    "source_name": {
                        "type": "string",
                        "description": "Specific source to summarize (optional)"
                    }
                }
            }
        ),
        Tool(
            name="register_data_source",
            description="Register a new data source",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Unique name for the data source"
                    },
                    "source_type": {
                        "type": "string",
                        "enum": ["file", "database", "api"],
                        "description": "Type of data source"
                    },
                    "config": {
                        "type": "object",
                        "description": "Configuration for the data source"
                    }
                },
                "required": ["name", "source_type", "config"]
            }
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
    """Handle tool calls."""
    
    if name == "query_data_source":
        return await query_data_source(
            arguments["source_name"],
            arguments["query"],
            arguments.get("limit", 10)
        )
    elif name == "search_across_sources":
        return await search_across_sources(
            arguments["query"],
            arguments.get("sources", list(data_manager.sources.keys())),
            arguments.get("limit", 5)
        )
    elif name == "get_data_summary":
        return await get_data_summary(arguments.get("source_name"))
    elif name == "register_data_source":
        return await register_data_source(
            arguments["name"],
            arguments["source_type"],
            arguments["config"]
        )
    else:
        raise ValueError(f"Unknown tool: {name}")

async def query_data_source(source_name: str, query: str, limit: int) -> List[TextContent]:
    """Query a specific data source."""
    if source_name not in data_manager.sources:
        return [TextContent(type="text", text=f"Data source '{source_name}' not found")]
    
    source = data_manager.sources[source_name]
    if not source['connected']:
        await data_manager.connect_source(source_name)
    
    if not source['connected']:
        return [TextContent(type="text", text=f"Failed to connect to data source '{source_name}'")]
    
    try:
        if source['type'] == 'file':
            results = await query_file_source(source['config'], query, limit)
        elif source['type'] == 'database':
            results = await query_database_source(source['config'], query, limit)
        elif source['type'] == 'api':
            results = await query_api_source(source['config'], query, limit)
        else:
            results = f"Unsupported source type: {source['type']}"
            
        return [TextContent(type="text", text=results)]
    except Exception as e:
        logger.error(f"Error querying source {source_name}: {e}")
        return [TextContent(type="text", text=f"Error querying source: {str(e)}")]

async def query_file_source(config: Dict[str, Any], query: str, limit: int) -> str:
    """Query file-based data source."""
    path = Path(config['path'])
    
    if not path.exists():
        return f"File path does not exist: {path}"
    
    if path.is_file():
        # Single file
        if path.suffix.lower() in ['.txt', '.md']:
            content = path.read_text(encoding='utf-8')
            # Simple text search
            lines = content.split('\n')
            matching_lines = [line for line in lines if query.lower() in line.lower()]
            return '\n'.join(matching_lines[:limit])
        elif path.suffix.lower() in ['.csv', '.json']:
            # Structured data
            if path.suffix.lower() == '.csv':
                df = pd.read_csv(path)
            else:
                df = pd.read_json(path)
            
            # Search in all columns
            mask = df.astype(str).apply(lambda x: x.str.contains(query, case=False, na=False)).any(axis=1)
            results = df[mask].head(limit)
            return results.to_string()
    
    elif path.is_dir():
        # Directory - search all files
        results = []
        for file_path in path.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in ['.txt', '.md']:
                try:
                    content = file_path.read_text(encoding='utf-8')
                    if query.lower() in content.lower():
                        results.append(f"File: {file_path.name}\n{content[:500]}...")
                        if len(results) >= limit:
                            break
                except Exception:
                    continue
        
        return '\n\n'.join(results) if results else "No matching files found"
    
    return "Unsupported file type"

async def query_database_source(config: Dict[str, Any], query: str, limit: int) -> str:
    """Query database data source."""
    conn_str = config['connection_string']
    
    try:
        conn = sqlite3.connect(conn_str)
        cursor = conn.cursor()
        
        # Get table names
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        results = []
        for table in tables:
            table_name = table[0]
            try:
                # Search in all text columns
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()
                text_columns = [col[1] for col in columns if 'TEXT' in col[2].upper()]
                
                if text_columns:
                    search_conditions = [f"{col} LIKE ?" for col in text_columns]
                    search_query = f"SELECT * FROM {table_name} WHERE {' OR '.join(search_conditions)} LIMIT {limit}"
                    search_params = [f"%{query}%" for _ in text_columns]
                    
                    cursor.execute(search_query, search_params)
                    rows = cursor.fetchall()
                    
                    if rows:
                        results.append(f"Table: {table_name}\n{str(rows)}")
            except Exception as e:
                logger.warning(f"Error searching table {table_name}: {e}")
        
        conn.close()
        return '\n\n'.join(results) if results else "No matching records found"
        
    except Exception as e:
        return f"Database query error: {str(e)}"

async def query_api_source(config: Dict[str, Any], query: str, limit: int) -> str:
    """Query API data source."""
    base_url = config['base_url']
    endpoint = config.get('search_endpoint', '/search')
    
    try:
        async with httpx.AsyncClient() as client:
            params = {
                'q': query,
                'limit': limit
            }
            
            response = await client.get(f"{base_url}{endpoint}", params=params)
            response.raise_for_status()
            
            data = response.json()
            return json.dumps(data, indent=2)
            
    except Exception as e:
        return f"API query error: {str(e)}"

async def search_across_sources(query: str, sources: List[str], limit: int) -> List[TextContent]:
    """Search across multiple data sources."""
    results = []
    
    for source_name in sources:
        if source_name in data_manager.sources:
            source_results = await query_data_source(source_name, query, limit)
            if source_results and source_results[0].text.strip():
                results.append(TextContent(
                    type="text",
                    text=f"=== Results from {source_name} ===\n{source_results[0].text}"
                ))
    
    return results if results else [TextContent(type="text", text="No results found across any sources")]

async def get_data_summary(source_name: Optional[str] = None) -> List[TextContent]:
    """Get summary of data sources."""
    if source_name:
        if source_name not in data_manager.sources:
            return [TextContent(type="text", text=f"Source '{source_name}' not found")]
        
        source = data_manager.sources[source_name]
        summary = f"Source: {source_name}\n"
        summary += f"Type: {source['type']}\n"
        summary += f"Connected: {source['connected']}\n"
        summary += f"Config: {json.dumps(source['config'], indent=2)}"
        
        return [TextContent(type="text", text=summary)]
    
    else:
        summary = "Available Data Sources:\n\n"
        for name, source in data_manager.sources.items():
            summary += f"- {name} ({source['type']}) - {'Connected' if source['connected'] else 'Disconnected'}\n"
        
        return [TextContent(type="text", text=summary)]

async def register_data_source(name: str, source_type: str, config: Dict[str, Any]) -> List[TextContent]:
    """Register a new data source."""
    await data_manager.register_source(name, source_type, config)
    connected = await data_manager.connect_source(name)
    
    status = "connected" if connected else "failed to connect"
    return [TextContent(type="text", text=f"Data source '{name}' registered and {status}")]

async def main():
    """Main entry point for the MCP server."""
    # Register some default data sources
    await data_manager.register_source(
        "sample_files",
        "file",
        {"path": "./data/sources"}
    )
    
    await data_manager.register_source(
        "sample_db",
        "database",
        {"connection_string": "./data/sample.db"}
    )
    
    # Run the server
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="genai-knowledge-assistant",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=None,
                    experimental_capabilities=None
                )
            )
        )

if __name__ == "__main__":
    asyncio.run(main())
