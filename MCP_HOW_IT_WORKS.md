# How MCP (Model Context Protocol) Works: Complete Guide

## 🎯 What is MCP?

**Model Context Protocol (MCP)** is a standardized protocol that enables AI models to interact with external data sources and tools. It acts as a **bridge** between AI systems and various data repositories, providing a unified interface for data access.

### **Core Concept:**
```
AI Model ↔ MCP Server ↔ Data Sources
```

The MCP server **translates** AI requests into appropriate data source queries and **formats** the results for the AI model.

---

## 🏗️ MCP Architecture in Your Project

### **1. MCP Server Components**

```python
# From your mcp_server/main.py
class DataSourceManager:
    """Manages different data sources and their integration."""
    
    def __init__(self):
        self.sources = {}  # Registry of available data sources
        self.cache = {}    # Caching for performance
```

**Key Components:**
- **DataSourceManager**: Central registry of all data sources
- **Tool Definitions**: Available operations (query, search, register)
- **Query Handlers**: Type-specific data retrieval logic
- **Connection Management**: Health checks and connection pooling

### **2. Data Source Registration**

```python
# How data sources are registered (from your code)
async def register_source(self, name: str, source_type: str, config: Dict[str, Any]):
    """Register a new data source."""
    self.sources[name] = {
        'type': source_type,      # 'file', 'database', 'api'
        'config': config,         # Connection details
        'connected': False       # Connection status
    }
```

**Default Sources in Your Project:**
```python
# From main() function
await data_manager.register_source(
    "sample_files",
    "file",
    {"path": "./data/sources"}  # Points to file directory
)

await data_manager.register_source(
    "sample_db", 
    "database",
    {"connection_string": "./data/sample.db"}  # SQLite database
)
```

---

## 🔍 How MCP Decides Where to Find Data

### **Decision Flow:**

```
1. AI Query → 2. Tool Selection → 3. Source Resolution → 4. Data Retrieval → 5. Response
```

### **Step-by-Step Process:**

#### **Step 1: Tool Selection**
```python
@server.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]):
    """Handle tool calls - this is where MCP decides what to do"""
    
    if name == "query_data_source":
        # Query specific source
        return await query_data_source(
            arguments["source_name"],  # Which source to query
            arguments["query"],        # What to search for
            arguments.get("limit", 10)  # How many results
        )
    elif name == "search_across_sources":
        # Search multiple sources
        return await search_across_sources(
            arguments["query"],
            arguments.get("sources", list(data_manager.sources.keys())),  # All sources if not specified
            arguments.get("limit", 5)
        )
```

#### **Step 2: Source Resolution**
```python
async def query_data_source(source_name: str, query: str, limit: int):
    """Query a specific data source - MCP decides HOW to query"""
    
    # 1. Check if source exists
    if source_name not in data_manager.sources:
        return [TextContent(type="text", text=f"Data source '{source_name}' not found")]
    
    # 2. Get source configuration
    source = data_manager.sources[source_name]
    
    # 3. Ensure connection
    if not source['connected']:
        await data_manager.connect_source(source_name)
    
    # 4. Route to appropriate handler based on type
    if source['type'] == 'file':
        results = await query_file_source(source['config'], query, limit)
    elif source['type'] == 'database':
        results = await query_database_source(source['config'], query, limit)
    elif source['type'] == 'api':
        results = await query_api_source(source['config'], query, limit)
```

#### **Step 3: Type-Specific Data Retrieval**

**File Source Handler:**
```python
async def query_file_source(config: Dict[str, Any], query: str, limit: int) -> str:
    """MCP decides HOW to search files"""
    path = Path(config['path'])
    
    if path.is_file():
        # Single file search
        if path.suffix.lower() in ['.txt', '.md']:
            content = path.read_text(encoding='utf-8')
            lines = content.split('\n')
            # Simple text matching
            matching_lines = [line for line in lines if query.lower() in line.lower()]
            return '\n'.join(matching_lines[:limit])
            
    elif path.is_dir():
        # Directory search - MCP scans all files
        results = []
        for file_path in path.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in ['.txt', '.md']:
                content = file_path.read_text(encoding='utf-8')
                if query.lower() in content.lower():
                    results.append(f"File: {file_path.name}\n{content[:500]}...")
                    if len(results) >= limit:
                        break
        return '\n\n'.join(results) if results else "No matching files found"
```

**Database Source Handler:**
```python
async def query_database_source(config: Dict[str, Any], query: str, limit: int) -> str:
    """MCP decides HOW to search database"""
    conn_str = config['connection_string']
    
    conn = sqlite3.connect(conn_str)
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    results = []
    for table in tables:
        table_name = table[0]
        # Get text columns
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        text_columns = [col[1] for col in columns if 'TEXT' in col[2].upper()]
        
        if text_columns:
            # Search in all text columns
            search_conditions = [f"{col} LIKE ?" for col in text_columns]
            search_query = f"SELECT * FROM {table_name} WHERE {' OR '.join(search_conditions)} LIMIT {limit}"
            search_params = [f"%{query}%" for _ in text_columns]
            
            cursor.execute(search_query, search_params)
            rows = cursor.fetchall()
            
            if rows:
                results.append(f"Table: {table_name}\n{str(rows)}")
    
    return '\n\n'.join(results) if results else "No matching records found"
```

---

## 🎯 Who Decides Where to Find Data?

### **1. MCP Server (The Decision Maker)**

The MCP server makes decisions based on:

#### **A. Tool Selection Logic**
```python
# MCP decides which tool to use based on the request
if name == "query_data_source":
    # User specified a specific source
    return await query_data_source(source_name, query, limit)
elif name == "search_across_sources":
    # User wants to search multiple sources
    return await search_across_sources(query, sources, limit)
```

#### **B. Source Type Routing**
```python
# MCP decides HOW to query based on source type
if source['type'] == 'file':
    # Use file system operations
    results = await query_file_source(source['config'], query, limit)
elif source['type'] == 'database':
    # Use SQL queries
    results = await query_database_source(source['config'], query, limit)
elif source['type'] == 'api':
    # Use HTTP requests
    results = await query_api_source(source['config'], query, limit)
```

#### **C. Connection Management**
```python
# MCP decides when to establish connections
async def connect_source(self, name: str) -> bool:
    source = self.sources[name]
    try:
        if source['type'] == 'file':
            # Check if path exists
            path = Path(source['config']['path'])
            source['connected'] = path.exists()
        elif source['type'] == 'database':
            # Test database connection
            conn_str = source['config']['connection_string']
            conn = sqlite3.connect(conn_str)
            conn.close()
            source['connected'] = True
        elif source['type'] == 'api':
            # Test API endpoint
            async with httpx.AsyncClient() as client:
                response = await client.get(source['config']['base_url'])
                source['connected'] = response.status_code == 200
    except Exception as e:
        source['connected'] = False
        return False
```

### **2. Configuration-Driven Decisions**

MCP uses configuration to make decisions:

```python
# Source configuration determines behavior
source_configs = {
    "sample_files": {
        "type": "file",
        "config": {"path": "./data/sources"}  # Tells MCP WHERE to look
    },
    "sample_db": {
        "type": "database", 
        "config": {"connection_string": "./data/sample.db"}  # Tells MCP HOW to connect
    }
}
```

### **3. Query-Specific Decisions**

MCP makes different decisions based on query characteristics:

```python
# Different search strategies for different file types
if path.suffix.lower() in ['.txt', '.md']:
    # Text search - line by line
    matching_lines = [line for line in lines if query.lower() in line.lower()]
elif path.suffix.lower() in ['.csv', '.json']:
    # Structured data search - column by column
    mask = df.astype(str).apply(lambda x: x.str.contains(query, case=False, na=False)).any(axis=1)
    results = df[mask].head(limit)
```

---

## 🔄 MCP Decision Flow Examples

### **Example 1: Querying Files**

```
User Query: "What is artificial intelligence?"
↓
MCP Tool Selection: "query_data_source" with source_name="sample_files"
↓
MCP Source Resolution: Check if "sample_files" exists in registry
↓
MCP Type Detection: source['type'] == 'file'
↓
MCP Path Resolution: config['path'] = "./data/sources"
↓
MCP File Discovery: Scan directory for .txt, .md files
↓
MCP Content Search: Search each file for "artificial intelligence"
↓
MCP Result Formatting: Return matching lines with file names
```

### **Example 2: Querying Database**

```
User Query: "Find users in Engineering department"
↓
MCP Tool Selection: "query_data_source" with source_name="sample_db"
↓
MCP Source Resolution: Check if "sample_db" exists
↓
MCP Type Detection: source['type'] == 'database'
↓
MCP Connection: Connect to SQLite database
↓
MCP Table Discovery: Find all tables (documents, users)
↓
MCP Column Analysis: Identify TEXT columns in each table
↓
MCP SQL Generation: CREATE LIKE queries for text columns
↓
MCP Result Formatting: Return matching records
```

### **Example 3: Multi-Source Search**

```
User Query: "AI insights"
↓
MCP Tool Selection: "search_across_sources" 
↓
MCP Source Enumeration: Get all registered sources
↓
MCP Parallel Queries: Query each source simultaneously
↓
MCP Result Aggregation: Combine results from all sources
↓
MCP Response Formatting: Return organized results by source
```

---

## 🎯 Key Decision Points

### **1. Source Selection**
- **Explicit**: User specifies `source_name`
- **Implicit**: MCP uses all available sources
- **Filtered**: MCP uses subset of sources

### **2. Query Strategy**
- **File Sources**: Text matching, directory scanning
- **Database Sources**: SQL LIKE queries, table scanning
- **API Sources**: HTTP requests with parameters

### **3. Result Formatting**
- **File Results**: Include file names and content snippets
- **Database Results**: Include table names and record data
- **API Results**: Include raw JSON responses

### **4. Error Handling**
- **Source Not Found**: Return error message
- **Connection Failed**: Attempt reconnection
- **Query Failed**: Return partial results or error

---

## 🛠️ MCP Configuration in Your Project

### **Available Tools (MCP decides what operations are possible):**

```python
tools = [
    Tool(
        name="query_data_source",
        description="Query data from a specific data source",
        inputSchema={
            "source_name": "string",  # MCP uses this to decide WHERE
            "query": "string",        # MCP uses this to decide WHAT
            "limit": "integer"        # MCP uses this to decide HOW MUCH
        }
    ),
    Tool(
        name="search_across_sources", 
        description="Search across multiple data sources",
        inputSchema={
            "query": "string",
            "sources": "array",       # MCP uses this to decide WHICH sources
            "limit": "integer"
        }
    ),
    Tool(
        name="get_data_summary",
        description="Get summary of available data sources"
    ),
    Tool(
        name="register_data_source",
        description="Register a new data source"
    )
]
```

### **Default Data Sources (MCP knows about these):**

```python
# MCP automatically registers these on startup
default_sources = {
    "sample_files": {
        "type": "file",
        "config": {"path": "./data/sources"},
        "connected": False
    },
    "sample_db": {
        "type": "database", 
        "config": {"connection_string": "./data/sample.db"},
        "connected": False
    }
}
```

---

## 🚀 MCP Benefits

### **1. Abstraction Layer**
- AI models don't need to know about specific data sources
- Unified interface for different data types
- Consistent query format regardless of underlying storage

### **2. Intelligent Routing**
- Automatic source type detection
- Appropriate query method selection
- Error handling and fallback mechanisms

### **3. Extensibility**
- Easy to add new data source types
- Dynamic source registration
- Pluggable query handlers

### **4. Performance Optimization**
- Connection pooling
- Caching mechanisms
- Parallel query execution

---

## 🎯 Summary

**MCP decides where to find data through:**

1. **Tool Selection**: Based on user request type
2. **Source Resolution**: Using registered source configurations
3. **Type Routing**: Different strategies for files, databases, APIs
4. **Query Execution**: Type-specific search algorithms
5. **Result Formatting**: Consistent response structure

**The MCP server acts as an intelligent router** that:
- **Knows** what data sources are available
- **Understands** how to query each source type
- **Decides** the best approach for each query
- **Manages** connections and error handling
- **Formats** results consistently

This makes MCP a powerful abstraction layer that enables AI models to seamlessly interact with diverse data sources without needing to understand the underlying storage mechanisms!

