#!/usr/bin/env python3
"""
Startup script for Generative AI Knowledge Assistant

This script starts all necessary services for the AI assistant:
1. MCP Server
2. FastAPI Backend
3. Sample data creation
4. Frontend build (if needed)
"""

import asyncio
import subprocess
import sys
import time
import os
from pathlib import Path
import signal
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ServiceManager:
    """Manages all services for the AI assistant."""
    
    def __init__(self):
        self.processes = []
        self.running = True
        
    def start_mcp_server(self):
        """Start MCP server."""
        logger.info("Starting MCP server...")
        try:
            process = subprocess.Popen([
                sys.executable, "mcp_server/main.py"
            ], cwd=Path.cwd())
            self.processes.append(process)
            logger.info(f"MCP server started with PID {process.pid}")
            return True
        except Exception as e:
            logger.error(f"Failed to start MCP server: {e}")
            return False
    
    def start_backend(self):
        """Start FastAPI backend."""
        logger.info("Starting FastAPI backend...")
        try:
            process = subprocess.Popen([
                sys.executable, "-m", "uvicorn", 
                "backend.main:app", 
                "--host", "0.0.0.0", 
                "--port", "8000", 
                "--reload"
            ], cwd=Path.cwd())
            self.processes.append(process)
            logger.info(f"Backend started with PID {process.pid}")
            return True
        except Exception as e:
            logger.error(f"Failed to start backend: {e}")
            return False
    
    def create_sample_data(self):
        """Create sample data."""
        logger.info("Creating sample data...")
        try:
            from mcp_server.create_sample_data import (
                create_sample_database,
                create_sample_files,
                create_sample_csv
            )
            
            create_sample_database()
            create_sample_files()
            create_sample_csv()
            
            logger.info("Sample data created successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to create sample data: {e}")
            return False
    
    def check_dependencies(self):
        """Check if all dependencies are installed."""
        logger.info("Checking dependencies...")
        
        required_packages = [
            "fastapi", "uvicorn", "openai", "langchain",
            "transformers", "pandas", "plotly", "dash"
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package)
            except ImportError:
                missing_packages.append(package)
        
        if missing_packages:
            logger.error(f"Missing packages: {missing_packages}")
            logger.error("Please install missing packages with: pip install -r requirements.txt")
            return False
        
        logger.info("All dependencies are available")
        return True
    
    def check_environment(self):
        """Check environment variables."""
        logger.info("Checking environment variables...")
        
        required_vars = ["OPENAI_API_KEY"]
        missing_vars = []
        
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            logger.error(f"Missing environment variables: {missing_vars}")
            logger.error("Please set the required environment variables")
            return False
        
        logger.info("Environment variables are set")
        return True
    
    def wait_for_service(self, url, timeout=30):
        """Wait for a service to be ready."""
        import httpx
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                response = httpx.get(url, timeout=5)
                if response.status_code == 200:
                    return True
            except Exception:
                pass
            time.sleep(1)
        
        return False
    
    def start_all_services(self):
        """Start all services."""
        logger.info("Starting Generative AI Knowledge Assistant...")
        
        # Check prerequisites
        if not self.check_dependencies():
            return False
        
        if not self.check_environment():
            return False
        
        # Create sample data
        if not self.create_sample_data():
            logger.warning("Failed to create sample data, continuing...")
        
        # Start MCP server
        if not self.start_mcp_server():
            logger.error("Failed to start MCP server")
            return False
        
        # Wait for MCP server
        logger.info("Waiting for MCP server to be ready...")
        if not self.wait_for_service("http://localhost:8001/health"):
            logger.error("MCP server failed to start")
            return False
        
        # Start backend
        if not self.start_backend():
            logger.error("Failed to start backend")
            return False
        
        # Wait for backend
        logger.info("Waiting for backend to be ready...")
        if not self.wait_for_service("http://localhost:8000/health"):
            logger.error("Backend failed to start")
            return False
        
        logger.info("All services started successfully!")
        logger.info("MCP Server: http://localhost:8001")
        logger.info("Backend API: http://localhost:8000")
        logger.info("API Documentation: http://localhost:8000/docs")
        logger.info("Frontend: http://localhost:3000 (if started separately)")
        
        return True
    
    def stop_all_services(self):
        """Stop all services."""
        logger.info("Stopping all services...")
        
        for process in self.processes:
            try:
                process.terminate()
                process.wait(timeout=5)
                logger.info(f"Stopped process {process.pid}")
            except subprocess.TimeoutExpired:
                process.kill()
                logger.info(f"Killed process {process.pid}")
            except Exception as e:
                logger.error(f"Error stopping process {process.pid}: {e}")
        
        self.processes.clear()
        logger.info("All services stopped")
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        logger.info(f"Received signal {signum}, shutting down...")
        self.running = False
        self.stop_all_services()
        sys.exit(0)

def main():
    """Main function."""
    service_manager = ServiceManager()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, service_manager.signal_handler)
    signal.signal(signal.SIGTERM, service_manager.signal_handler)
    
    try:
        if service_manager.start_all_services():
            logger.info("Services are running. Press Ctrl+C to stop.")
            
            # Keep the script running
            while service_manager.running:
                time.sleep(1)
                
                # Check if processes are still running
                for process in service_manager.processes:
                    if process.poll() is not None:
                        logger.error(f"Process {process.pid} has stopped unexpectedly")
                        service_manager.running = False
                        break
        else:
            logger.error("Failed to start services")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        service_manager.stop_all_services()

if __name__ == "__main__":
    main()
