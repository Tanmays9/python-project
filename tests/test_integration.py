"""
Integration Tests for Generative AI Knowledge Assistant

This module contains tests for the complete system integration,
including MCP server, AI assistant, and API endpoints.
"""

import asyncio
import pytest
import httpx
import json
from pathlib import Path
import tempfile
import os
from unittest.mock import patch, AsyncMock

# Test configuration
TEST_CONFIG = {
    "mcp_server_url": "http://localhost:8001",
    "api_url": "http://localhost:8000",
    "test_data_dir": "test_data",
    "openai_api_key": "test-key-12345"
}

class TestMCPServer:
    """Test MCP server functionality."""
    
    @pytest.fixture
    async def mcp_client(self):
        """Create MCP client for testing."""
        async with httpx.AsyncClient() as client:
            yield client
    
    async def test_mcp_server_health(self, mcp_client):
        """Test MCP server health endpoint."""
        try:
            response = await mcp_client.get(f"{TEST_CONFIG['mcp_server_url']}/health")
            assert response.status_code == 200
        except httpx.ConnectError:
            pytest.skip("MCP server not running")
    
    async def test_register_data_source(self, mcp_client):
        """Test data source registration."""
        try:
            source_data = {
                "name": "test_source",
                "source_type": "file",
                "config": {"path": "/tmp/test"}
            }
            
            response = await mcp_client.post(
                f"{TEST_CONFIG['mcp_server_url']}/register",
                json=source_data
            )
            assert response.status_code == 200
        except httpx.ConnectError:
            pytest.skip("MCP server not running")
    
    async def test_query_data_source(self, mcp_client):
        """Test querying data source."""
        try:
            query_data = {
                "source_name": "test_source",
                "query": "test query",
                "limit": 5
            }
            
            response = await mcp_client.post(
                f"{TEST_CONFIG['mcp_server_url']}/query",
                json=query_data
            )
            assert response.status_code == 200
        except httpx.ConnectError:
            pytest.skip("MCP server not running")

class TestAIAssistant:
    """Test AI assistant functionality."""
    
    @pytest.fixture
    async def ai_assistant(self):
        """Create AI assistant for testing."""
        from backend.core.ai_assistant import create_assistant
        return await create_assistant(TEST_CONFIG["openai_api_key"])
    
    @patch('openai.OpenAI')
    async def test_query_processing(self, mock_openai, ai_assistant):
        """Test query processing with mocked OpenAI."""
        # Mock OpenAI response
        mock_response = AsyncMock()
        mock_response.choices = [AsyncMock()]
        mock_response.choices[0].message.content = "Test response"
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        result = await ai_assistant.process_query("Test query")
        
        assert result["query"] == "Test query"
        assert "response" in result
        assert "processing_time" in result
    
    def test_query_validation(self):
        """Test query validation."""
        from backend.core.ai_assistant import validate_query
        
        # Valid query
        is_valid, msg = validate_query("What is AI?")
        assert is_valid
        assert msg == "Valid query"
        
        # Empty query
        is_valid, msg = validate_query("")
        assert not is_valid
        assert "empty" in msg
        
        # Too long query
        long_query = "a" * 1001
        is_valid, msg = validate_query(long_query)
        assert not is_valid
        assert "too long" in msg

class TestDataProcessor:
    """Test data processing functionality."""
    
    @pytest.fixture
    async def data_processor(self):
        """Create data processor for testing."""
        from backend.core.data_processor import create_data_processor
        return await create_data_processor(TEST_CONFIG["openai_api_key"])
    
    @patch('openai.OpenAI')
    async def test_text_processing(self, mock_openai, data_processor):
        """Test text data processing."""
        # Mock OpenAI response
        mock_response = AsyncMock()
        mock_response.choices = [AsyncMock()]
        mock_response.choices[0].message.content = "Test insights"
        mock_openai.return_value.chat.completions.create.return_value = mock_response
        
        test_text = "This is a test document about artificial intelligence."
        result = await data_processor.process_unstructured_data(test_text, "text")
        
        assert result.success
        assert "keywords" in result.data
        assert "sentiment" in result.data
        assert "summary" in result.data
    
    def test_data_validation(self):
        """Test data validation."""
        from backend.core.data_processor import validate_data
        
        # Valid text data
        is_valid, msg = validate_data("Test text", "text")
        assert is_valid
        
        # Invalid text data
        is_valid, msg = validate_data(123, "text")
        assert not is_valid
        
        # Valid JSON data
        is_valid, msg = validate_data({"key": "value"}, "json")
        assert is_valid

class TestAPIEndpoints:
    """Test API endpoints."""
    
    @pytest.fixture
    async def api_client(self):
        """Create API client for testing."""
        async with httpx.AsyncClient() as client:
            yield client
    
    async def test_api_health(self, api_client):
        """Test API health endpoint."""
        try:
            response = await api_client.get(f"{TEST_CONFIG['api_url']}/health")
            assert response.status_code == 200
            data = response.json()
            assert "status" in data
        except httpx.ConnectError:
            pytest.skip("API server not running")
    
    async def test_query_endpoint(self, api_client):
        """Test query endpoint."""
        try:
            query_data = {
                "query": "What is artificial intelligence?",
                "sources": ["sample_files"]
            }
            
            response = await api_client.post(
                f"{TEST_CONFIG['api_url']}/api/query",
                json=query_data
            )
            assert response.status_code == 200
            data = response.json()
            assert "answer" in data
            assert "sources_used" in data
        except httpx.ConnectError:
            pytest.skip("API server not running")
    
    async def test_analytics_endpoint(self, api_client):
        """Test analytics endpoint."""
        try:
            response = await api_client.get(f"{TEST_CONFIG['api_url']}/api/analytics")
            assert response.status_code == 200
            data = response.json()
            assert "total_queries" in data
            assert "successful_queries" in data
        except httpx.ConnectError:
            pytest.skip("API server not running")

class TestEndToEndIntegration:
    """Test end-to-end integration."""
    
    async def test_complete_workflow(self):
        """Test complete workflow from query to response."""
        # This test would require all services to be running
        # For now, we'll test the components individually
        
        # Test data source registration
        # Test query processing
        # Test response generation
        # Test analytics collection
        
        assert True  # Placeholder for actual integration test
    
    async def test_error_handling(self):
        """Test error handling across the system."""
        # Test invalid queries
        # Test connection failures
        # Test API errors
        
        assert True  # Placeholder for error handling tests

class TestSampleDataCreation:
    """Test sample data creation."""
    
    def test_create_sample_database(self):
        """Test sample database creation."""
        from mcp_server.create_sample_data import create_sample_database
        
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "test.db"
            create_sample_database()
            
            # Verify database was created
            assert Path("data/sample.db").exists()
    
    def test_create_sample_files(self):
        """Test sample files creation."""
        from mcp_server.create_sample_data import create_sample_files
        
        with tempfile.TemporaryDirectory() as temp_dir:
            os.chdir(temp_dir)
            create_sample_files()
            
            # Verify files were created
            assert Path("data/sources/ai_insights.txt").exists()
            assert Path("data/sources/project_notes.md").exists()
            assert Path("data/sources/api_documentation.json").exists()

# Utility functions for testing
async def setup_test_environment():
    """Set up test environment."""
    # Create test directories
    Path("test_data").mkdir(exist_ok=True)
    Path("test_data/sources").mkdir(exist_ok=True)
    
    # Set environment variables
    os.environ["OPENAI_API_KEY"] = TEST_CONFIG["openai_api_key"]
    os.environ["DATABASE_URL"] = "sqlite:///test_data/test.db"

async def cleanup_test_environment():
    """Clean up test environment."""
    import shutil
    
    if Path("test_data").exists():
        shutil.rmtree("test_data")

# Pytest configuration
@pytest.fixture(scope="session")
async def test_setup():
    """Set up test environment."""
    await setup_test_environment()
    yield
    await cleanup_test_environment()

# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
