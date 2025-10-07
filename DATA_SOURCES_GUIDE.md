# Data Sources in Generative AI Knowledge Assistant

## 📊 Complete Data Source Overview

The Generative AI Knowledge Assistant integrates with multiple data sources through the Model Context Protocol (MCP) server. Here's a comprehensive breakdown of all data sources, their locations, and how they're accessed.

---

## 🗂️ Data Source Architecture

### **Data Source Manager**
The system uses a centralized `DataSourceManager` class that handles:
- **Source Registration**: Adding new data sources
- **Connection Management**: Testing and maintaining connections
- **Query Routing**: Directing queries to appropriate handlers
- **Error Handling**: Graceful failure management

### **Supported Source Types**
1. **File Sources** - Local file system access
2. **Database Sources** - SQLite database connections
3. **API Sources** - External REST API endpoints

---

## 📁 File-Based Data Sources

### **Source Name**: `sample_files`
- **Type**: File System
- **Location**: `./data/sources/`
- **Configuration**: `{"path": "./data/sources"}`

#### **Files Included**:

##### 1. **AI Insights Document** (`ai_insights.txt`)
```
Location: data/sources/ai_insights.txt
Content: Comprehensive AI knowledge base
Topics Covered:
- AI Trends (LLMs, Multimodal AI, Edge AI, Ethics)
- Machine Learning Applications (NLP, Computer Vision, Analytics)
- Future Directions (AGI, Quantum ML, Neuromorphic Computing)
```

##### 2. **Project Documentation** (`project_notes.md`)
```
Location: data/sources/project_notes.md
Content: Project technical documentation
Sections:
- Project Overview
- Features List
- Architecture Description
- Technology Stack
```

##### 3. **API Documentation** (`api_documentation.json`)
```
Location: data/sources/api_documentation.json
Content: Structured API reference
Structure:
- Endpoints definitions
- Request/Response schemas
- Parameter specifications
```

##### 4. **Products Dataset** (`products.csv`)
```
Location: data/sources/products.csv
Content: Product catalog data
Columns:
- id: Product identifier
- name: Product name
- category: Product category (AI, Analytics, Reporting, UI, Infrastructure)
- price: Product price
- description: Product description
Sample Data:
1,AI Assistant,AI,99.99,Advanced AI assistant with natural language processing
2,Data Analyzer,Analytics,149.99,Powerful data analysis tool with visualization
3,Report Generator,Reporting,79.99,Automated report generation system
4,Dashboard,UI,199.99,Interactive dashboard for data visualization
5,API Gateway,Infrastructure,299.99,High-performance API gateway service
```

##### 5. **Analytics Dataset** (`analytics.csv`)
```
Location: data/sources/analytics.csv
Content: System usage analytics
Columns:
- date: Date of metrics
- queries: Number of queries processed
- users: Number of active users
- avg_response_time: Average response time in seconds
- success_rate: Success rate percentage
Sample Data:
2024-01-01,150,25,1.2,0.95
2024-01-02,200,30,1.1,0.97
2024-01-03,175,28,1.3,0.94
2024-01-04,225,35,1.0,0.98
2024-01-05,300,40,0.9,0.99
```

#### **File Query Processing**:
```python
async def query_file_source(config: Dict[str, Any], query: str, limit: int) -> str:
    """
    Query file-based data sources
    Supports: .txt, .md, .csv, .json files
    """
    path = Path(config['path'])
    
    if path.is_file():
        # Single file processing
        if path.suffix.lower() in ['.txt', '.md']:
            content = path.read_text(encoding='utf-8')
            # Simple text search
            lines = content.split('\n')
            matching_lines = [line for line in lines if query.lower() in line.lower()]
            return '\n'.join(matching_lines[:limit])
            
        elif path.suffix.lower() in ['.csv', '.json']:
            # Structured data processing
            if path.suffix.lower() == '.csv':
                df = pd.read_csv(path)
            else:
                df = pd.read_json(path)
            
            # Search in all columns
            mask = df.astype(str).apply(lambda x: x.str.contains(query, case=False, na=False)).any(axis=1)
            results = df[mask].head(limit)
            return results.to_string()
    
    elif path.is_dir():
        # Directory scanning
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
```

---

## 🗄️ Database Data Sources

### **Source Name**: `sample_db`
- **Type**: SQLite Database
- **Location**: `./data/sample.db`
- **Configuration**: `{"connection_string": "./data/sample.db"}`

#### **Database Schema**:

##### **Documents Table**
```sql
CREATE TABLE documents (
    id INTEGER PRIMARY KEY,
    title TEXT,
    content TEXT,
    category TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

**Sample Data**:
```sql
INSERT INTO documents VALUES
(1, 'AI Research Paper', 'This paper discusses the latest advances in artificial intelligence and machine learning techniques.', 'Research'),
(2, 'Project Documentation', 'Complete documentation for the Generative AI Knowledge Assistant project.', 'Documentation'),
(3, 'API Reference', 'Detailed API documentation for all endpoints and data structures.', 'Technical'),
(4, 'User Guide', 'Step-by-step guide for using the AI assistant dashboard.', 'User Manual'),
(5, 'Database Schema', 'Database design and schema documentation for the project.', 'Technical');
```

##### **Users Table**
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    name TEXT,
    email TEXT,
    department TEXT,
    role TEXT
)
```

**Sample Data**:
```sql
INSERT INTO users VALUES
(1, 'John Doe', 'john.doe@example.com', 'Engineering', 'Developer'),
(2, 'Jane Smith', 'jane.smith@example.com', 'Product', 'Manager'),
(3, 'Bob Johnson', 'bob.johnson@example.com', 'Engineering', 'Data Scientist'),
(4, 'Alice Brown', 'alice.brown@example.com', 'Design', 'UX Designer'),
(5, 'Charlie Wilson', 'charlie.wilson@example.com', 'Engineering', 'DevOps');
```

#### **Database Query Processing**:
```python
async def query_database_source(config: Dict[str, Any], query: str, limit: int) -> str:
    """
    Query SQLite database sources
    Searches across all TEXT columns in all tables
    """
    conn_str = config['connection_string']
    
    try:
        conn = sqlite3.connect(conn_str)
        cursor = conn.cursor()
        
        # Get all table names
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        results = []
        for table in tables:
            table_name = table[0]
            try:
                # Get column information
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
            except Exception as e:
                logger.warning(f"Error searching table {table_name}: {e}")
        
        conn.close()
        return '\n\n'.join(results) if results else "No matching records found"
        
    except Exception as e:
        return f"Database query error: {str(e)}"
```

---

## 🌐 API Data Sources

### **Source Type**: External REST APIs
- **Type**: HTTP/REST API
- **Configuration**: `{"base_url": "https://api.example.com", "search_endpoint": "/search"}`

#### **API Query Processing**:
```python
async def query_api_source(config: Dict[str, Any], query: str, limit: int) -> str:
    """
    Query external API sources
    Makes HTTP requests to configured endpoints
    """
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
```

---

## 🔍 Data Source Registration & Management

### **Default Data Sources** (Auto-registered on startup):
```python
async def main():
    """Main entry point for the MCP server."""
    # Register default data sources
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
```

### **Dynamic Source Registration**:
```python
async def register_data_source(name: str, source_type: str, config: Dict[str, Any]):
    """
    Register a new data source dynamically
    Supported types: 'file', 'database', 'api'
    """
    await data_manager.register_source(name, source_type, config)
    connected = await data_manager.connect_source(name)
    
    status = "connected" if connected else "failed to connect"
    return f"Data source '{name}' registered and {status}"
```

---

## 📊 Data Source Query Tools

### **Available MCP Tools**:

#### 1. **Query Single Source**
```python
Tool(
    name="query_data_source",
    description="Query data from a specific data source",
    inputSchema={
        "source_name": "string",  # Name of registered source
        "query": "string",         # Search query
        "limit": "integer"        # Max results (default: 10)
    }
)
```

#### 2. **Search Across Sources**
```python
Tool(
    name="search_across_sources",
    description="Search across multiple data sources simultaneously",
    inputSchema={
        "query": "string",         # Search query
        "sources": "array",        # List of source names
        "limit": "integer"        # Max results per source (default: 5)
    }
)
```

#### 3. **Get Data Summary**
```python
Tool(
    name="get_data_summary",
    description="Get a summary of available data sources and their content",
    inputSchema={
        "source_name": "string"    # Optional specific source
    }
)
```

#### 4. **Register New Source**
```python
Tool(
    name="register_data_source",
    description="Register a new data source",
    inputSchema={
        "name": "string",         # Unique source name
        "source_type": "string",  # 'file', 'database', or 'api'
        "config": "object"       # Source-specific configuration
    }
)
```

---

## 🔄 Data Flow Architecture

### **Query Processing Flow**:
```
User Query → MCP Server → Data Source Manager → Specific Handler → Data Source → Results
     ↓              ↓              ↓                    ↓              ↓
1. Query Input  2. Tool Call   3. Source Lookup   4. Type Handler  5. Data Retrieval
     ↓              ↓              ↓                    ↓              ↓
6. Result Format ← 5. Data Return ← 4. Query Execute ← 3. Connection ← 2. Source Config
```

### **Multi-Source Search Flow**:
```
Query → Search Across Sources → Parallel Queries → Aggregate Results → Formatted Response
  ↓              ↓                    ↓                ↓                    ↓
User Input → Source Selection → Individual Queries → Result Collection → Combined Output
```

---

## 📈 Data Source Analytics

### **Connection Status Monitoring**:
- **Connected**: Source is accessible and responding
- **Disconnected**: Source is registered but not accessible
- **Error**: Source connection failed

### **Query Performance Tracking**:
- Response times per source type
- Success/failure rates
- Data volume processed
- Cache hit rates

### **Usage Statistics**:
- Most queried sources
- Query patterns by source type
- Peak usage times
- Error frequency by source

---

## 🛠️ Adding New Data Sources

### **File Source Example**:
```python
await register_data_source(
    name="my_documents",
    source_type="file",
    config={"path": "/path/to/documents"}
)
```

### **Database Source Example**:
```python
await register_data_source(
    name="production_db",
    source_type="database",
    config={"connection_string": "postgresql://user:pass@host:port/db"}
)
```

### **API Source Example**:
```python
await register_data_source(
    name="external_api",
    source_type="api",
    config={
        "base_url": "https://api.example.com",
        "search_endpoint": "/search",
        "api_key": "your-api-key"
    }
)
```

---

## 🎯 Key Features

### **Intelligent Query Routing**:
- Automatic source type detection
- Query optimization per source type
- Fallback mechanisms for failed sources

### **Data Format Support**:
- **Text Files**: .txt, .md (plain text search)
- **Structured Data**: .csv, .json (column-based search)
- **Databases**: SQLite, PostgreSQL (SQL-based search)
- **APIs**: REST endpoints (parameterized search)

### **Performance Optimization**:
- Connection pooling for databases
- Async processing for APIs
- Caching for frequently accessed data
- Parallel processing for multi-source queries

### **Error Handling**:
- Graceful degradation when sources fail
- Detailed error logging
- User-friendly error messages
- Automatic retry mechanisms

---

## 📋 Summary

The Generative AI Knowledge Assistant supports **3 main data source types**:

1. **📁 File Sources** (5 sample files)
   - AI insights, project docs, API reference
   - Product catalog and analytics CSV data
   - Located in `./data/sources/`

2. **🗄️ Database Sources** (1 SQLite database)
   - Documents table with 5 records
   - Users table with 5 records
   - Located at `./data/sample.db`

3. **🌐 API Sources** (configurable)
   - External REST API endpoints
   - Configurable base URLs and endpoints
   - Support for authentication

All sources are managed through the **MCP server** with **4 query tools** for flexible data access and **dynamic registration** capabilities for extensibility.

