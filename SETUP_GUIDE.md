# Generative AI Knowledge Assistant - Complete Setup Guide

## Overview

This project implements a comprehensive Generative AI Knowledge Assistant that uses Model Context Protocol (MCP) to integrate multiple data sources, enabling users to ask complex queries and get context-aware answers.

## Features

✅ **MCP Integration**: Seamless integration with multiple data sources (files, databases, APIs)  
✅ **AI-Powered Processing**: LLM-powered summarization and content generation  
✅ **Interactive Dashboard**: React.js + Plotly/Dash visualization interface  
✅ **Context-Aware Queries**: Intelligent query processing with multi-source context  
✅ **Real-time Analytics**: User interaction metrics and query performance tracking  
✅ **Data Processing Pipeline**: Unstructured data summarization and insights generation  

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React.js      │    │   FastAPI       │    │   MCP Server    │
│   Frontend      │◄──►│   Backend       │◄──►│   Data Sources  │
│   Dashboard     │    │   API           │    │   Integration   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Plotly/Dash   │    │   AI Assistant  │    │   File System   │
│   Visualizations│    │   Core Engine    │    │   Databases     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Quick Start

### 1. Prerequisites

- Python 3.8+
- Node.js 16+
- OpenAI API Key

### 2. Installation

```bash
# Clone the repository
git clone <repository-url>
cd genai-knowledge-assistant

# Install Python dependencies
pip install -r requirements.txt

# Install frontend dependencies
cd frontend
npm install
cd ..
```

### 3. Environment Setup

Create a `.env` file in the root directory:

```bash
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4-turbo-preview

# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/genai_db
MONGODB_URL=mongodb://localhost:27017/genai_db

# MCP Server Configuration
MCP_SERVER_HOST=localhost
MCP_SERVER_PORT=8001

# API Configuration
API_HOST=localhost
API_PORT=8000
API_SECRET_KEY=your_secret_key_here

# Dashboard Configuration
DASHBOARD_PORT=3000
```

### 4. Start Services

#### Option A: Automated Startup (Recommended)
```bash
python start_services.py
```

#### Option B: Manual Startup
```bash
# Terminal 1: Start MCP Server
python mcp_server/main.py

# Terminal 2: Start Backend API
python backend/main.py

# Terminal 3: Start Frontend
cd frontend
npm start
```

### 5. Access the Application

- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **MCP Server**: http://localhost:8001

## Usage

### 1. Query Interface

Navigate to the Query Interface in the dashboard to:
- Ask questions about your data sources
- Select specific data sources for queries
- View conversation history
- Export conversation data

### 2. Data Sources Management

In the Data Sources section, you can:
- View connected data sources
- Add new data sources (files, databases, APIs)
- Configure source settings
- Monitor source status

### 3. Analytics Dashboard

The Analytics section provides:
- Query volume trends
- Success rates and performance metrics
- Data source usage statistics
- System health monitoring

### 4. Settings Configuration

Configure your assistant in Settings:
- API keys and endpoints
- Performance settings (caching, limits)
- Notification preferences
- Theme and language settings

## API Endpoints

### Query Processing
```bash
POST /api/query
{
  "query": "What is artificial intelligence?",
  "sources": ["sample_files", "sample_db"]
}
```

### Data Processing
```bash
POST /api/process-data
{
  "data": "Your text data here",
  "data_type": "text",
  "generate_report": true
}
```

### Analytics
```bash
GET /api/analytics
```

### Data Sources
```bash
GET /api/sources
POST /api/sources
```

## MCP Tools

The MCP server provides these tools:

- `query_data_source`: Query a specific data source
- `search_across_sources`: Search across multiple sources
- `get_data_summary`: Get summary of available data
- `register_data_source`: Register a new data source

## Data Sources

### Supported Types

1. **File Sources**
   - Text files (.txt, .md)
   - CSV files
   - JSON files
   - Directory scanning

2. **Database Sources**
   - SQLite
   - PostgreSQL
   - MongoDB

3. **API Sources**
   - REST APIs
   - GraphQL endpoints

### Sample Data

The system includes sample data:
- AI insights document
- Project documentation
- API reference
- Sample database with documents and users
- CSV files with products and analytics data

## Development

### Project Structure

```
├── backend/                 # FastAPI backend
│   ├── api/                # API endpoints
│   ├── core/               # Core business logic
│   ├── models/             # Data models
│   └── services/           # Service layer
├── frontend/               # React.js dashboard
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Dashboard pages
│   │   └── utils/          # Utility functions
├── mcp_server/             # MCP server implementation
│   ├── tools/              # MCP tools
│   └── integrations/       # Data source integrations
├── data/                   # Sample data and configurations
└── tests/                  # Test files
```

### Running Tests

```bash
# Run integration tests
python -m pytest tests/test_integration.py -v

# Run specific test categories
python -m pytest tests/test_integration.py::TestAIAssistant -v
```

### Adding New Data Sources

1. Create integration in `mcp_server/integrations/`
2. Register the source type in `mcp_server/main.py`
3. Add frontend support in `frontend/src/pages/DataSources.tsx`
4. Update API endpoints if needed

## Troubleshooting

### Common Issues

1. **MCP Server Connection Failed**
   - Check if MCP server is running on port 8001
   - Verify MCP server configuration

2. **OpenAI API Errors**
   - Verify API key is set correctly
   - Check API quota and billing

3. **Frontend Build Errors**
   - Ensure Node.js 16+ is installed
   - Run `npm install` in frontend directory

4. **Database Connection Issues**
   - Check database URLs in environment variables
   - Ensure databases are running and accessible

### Logs

- Backend logs: Console output
- MCP server logs: Console output
- Frontend logs: Browser console
- System logs: `logs/` directory

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the API documentation at `/docs`

---

**Built with ❤️ using FastAPI, React.js, OpenAI GPT, and Model Context Protocol**
