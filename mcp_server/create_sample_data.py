"""
Sample data sources and tools for the MCP server
"""

import sqlite3
import json
from pathlib import Path
import pandas as pd

def create_sample_database():
    """Create a sample SQLite database with test data."""
    db_path = Path("data/sample.db")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY,
            title TEXT,
            content TEXT,
            category TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT,
            department TEXT,
            role TEXT
        )
    ''')
    
    # Insert sample data
    documents_data = [
        ("AI Research Paper", "This paper discusses the latest advances in artificial intelligence and machine learning techniques.", "Research"),
        ("Project Documentation", "Complete documentation for the Generative AI Knowledge Assistant project.", "Documentation"),
        ("API Reference", "Detailed API documentation for all endpoints and data structures.", "Technical"),
        ("User Guide", "Step-by-step guide for using the AI assistant dashboard.", "User Manual"),
        ("Database Schema", "Database design and schema documentation for the project.", "Technical")
    ]
    
    cursor.executemany(
        "INSERT INTO documents (title, content, category) VALUES (?, ?, ?)",
        documents_data
    )
    
    users_data = [
        ("John Doe", "john.doe@example.com", "Engineering", "Developer"),
        ("Jane Smith", "jane.smith@example.com", "Product", "Manager"),
        ("Bob Johnson", "bob.johnson@example.com", "Engineering", "Data Scientist"),
        ("Alice Brown", "alice.brown@example.com", "Design", "UX Designer"),
        ("Charlie Wilson", "charlie.wilson@example.com", "Engineering", "DevOps")
    ]
    
    cursor.executemany(
        "INSERT INTO users (name, email, department, role) VALUES (?, ?, ?, ?)",
        users_data
    )
    
    conn.commit()
    conn.close()
    print(f"Sample database created at {db_path}")

def create_sample_files():
    """Create sample text files for testing."""
    data_dir = Path("data/sources")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    # Create sample text files
    sample_files = {
        "ai_insights.txt": """
Artificial Intelligence Insights

Key Trends in AI:
- Large Language Models are becoming more efficient
- Multimodal AI systems are gaining traction
- Edge AI deployment is increasing
- AI ethics and governance are critical concerns

Machine Learning Applications:
- Natural Language Processing
- Computer Vision
- Predictive Analytics
- Recommendation Systems
- Autonomous Systems

Future Directions:
- AGI development
- Quantum Machine Learning
- Neuromorphic Computing
- AI-Human Collaboration
        """,
        
        "project_notes.md": """
# Generative AI Knowledge Assistant Project

## Overview
This project implements a comprehensive AI assistant using Model Context Protocol (MCP) for data integration.

## Features
- Multi-source data integration
- LLM-powered query processing
- Interactive dashboard
- Real-time analytics

## Architecture
- MCP Server for data source integration
- FastAPI backend for API endpoints
- React.js frontend for user interface
- SQLite database for data storage

## Technologies Used
- Python/FastAPI
- React.js
- OpenAI GPT models
- Plotly/Dash for visualizations
- SQLite database
        """,
        
        "api_documentation.json": """
{
  "endpoints": {
    "query": {
      "path": "/api/query",
      "method": "POST",
      "description": "Submit a query to the AI assistant",
      "parameters": {
        "query": "string",
        "sources": "array of strings",
        "context": "object"
      }
    },
    "sources": {
      "path": "/api/sources",
      "method": "GET",
      "description": "List available data sources"
    },
    "analytics": {
      "path": "/api/analytics",
      "method": "GET",
      "description": "Get usage analytics and metrics"
    }
  },
  "models": {
    "QueryRequest": {
      "query": "string",
      "sources": ["string"],
      "context": "object"
    },
    "QueryResponse": {
      "answer": "string",
      "sources": ["string"],
      "confidence": "float",
      "metadata": "object"
    }
  }
}
        """
    }
    
    for filename, content in sample_files.items():
        file_path = data_dir / filename
        file_path.write_text(content.strip())
        print(f"Created sample file: {file_path}")

def create_sample_csv():
    """Create sample CSV files for testing."""
    data_dir = Path("data/sources")
    
    # Create sample CSV data
    csv_data = {
        "products.csv": pd.DataFrame({
            "id": [1, 2, 3, 4, 5],
            "name": ["AI Assistant", "Data Analyzer", "Report Generator", "Dashboard", "API Gateway"],
            "category": ["AI", "Analytics", "Reporting", "UI", "Infrastructure"],
            "price": [99.99, 149.99, 79.99, 199.99, 299.99],
            "description": [
                "Advanced AI assistant with natural language processing",
                "Powerful data analysis tool with visualization",
                "Automated report generation system",
                "Interactive dashboard for data visualization",
                "High-performance API gateway service"
            ]
        }),
        
        "analytics.csv": pd.DataFrame({
            "date": ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"],
            "queries": [150, 200, 175, 225, 300],
            "users": [25, 30, 28, 35, 40],
            "avg_response_time": [1.2, 1.1, 1.3, 1.0, 0.9],
            "success_rate": [0.95, 0.97, 0.94, 0.98, 0.99]
        })
    }
    
    for filename, df in csv_data.items():
        file_path = data_dir / filename
        df.to_csv(file_path, index=False)
        print(f"Created sample CSV: {file_path}")

if __name__ == "__main__":
    print("Creating sample data sources...")
    create_sample_database()
    create_sample_files()
    create_sample_csv()
    print("Sample data sources created successfully!")
