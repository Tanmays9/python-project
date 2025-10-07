"""
Analytics Service

This module handles analytics and metrics collection for the AI assistant.
"""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import sqlite3
from pathlib import Path

logger = logging.getLogger(__name__)

class AnalyticsService:
    """Service for collecting and analyzing usage metrics."""
    
    def __init__(self, db_path: str = "data/analytics.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Initialize analytics database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS queries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                sources TEXT,
                processing_time REAL,
                success BOOLEAN,
                error TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS data_processing (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_type TEXT NOT NULL,
                processing_time REAL,
                success BOOLEAN,
                error TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS source_registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_name TEXT NOT NULL,
                source_type TEXT NOT NULL,
                success BOOLEAN,
                error TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    async def log_query(self, query: str, sources: Optional[List[str]], 
                       processing_time: float, success: bool, 
                       error: Optional[str] = None):
        """Log a query event."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            sources_json = json.dumps(sources) if sources else None
            
            cursor.execute('''
                INSERT INTO queries (query, sources, processing_time, success, error)
                VALUES (?, ?, ?, ?, ?)
            ''', (query, sources_json, processing_time, success, error))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Error logging query: {e}")
    
    async def log_data_processing(self, data_type: str, processing_time: float,
                                 success: bool, error: Optional[str] = None):
        """Log a data processing event."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO data_processing (data_type, processing_time, success, error)
                VALUES (?, ?, ?, ?)
            ''', (data_type, processing_time, success, error))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Error logging data processing: {e}")
    
    async def log_source_registration(self, source_name: str, source_type: str,
                                     success: bool, error: Optional[str] = None):
        """Log a source registration event."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO source_registrations (source_name, source_type, success, error)
                VALUES (?, ?, ?, ?)
            ''', (source_name, source_type, success, error))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Error logging source registration: {e}")
    
    async def get_metrics(self) -> Dict[str, Any]:
        """Get comprehensive analytics metrics."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Query metrics
            cursor.execute('''
                SELECT COUNT(*) as total_queries,
                       SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as successful_queries,
                       SUM(CASE WHEN success = 0 THEN 1 ELSE 0 END) as failed_queries,
                       AVG(processing_time) as avg_processing_time
                FROM queries
                WHERE timestamp >= datetime('now', '-7 days')
            ''')
            query_stats = cursor.fetchone()
            
            # Most used sources
            cursor.execute('''
                SELECT sources, COUNT(*) as count
                FROM queries
                WHERE sources IS NOT NULL AND timestamp >= datetime('now', '-7 days')
                GROUP BY sources
                ORDER BY count DESC
                LIMIT 5
            ''')
            source_usage = cursor.fetchall()
            
            # Query trends (last 7 days)
            cursor.execute('''
                SELECT DATE(timestamp) as date, COUNT(*) as count
                FROM queries
                WHERE timestamp >= datetime('now', '-7 days')
                GROUP BY DATE(timestamp)
                ORDER BY date
            ''')
            query_trends = cursor.fetchall()
            
            # Data processing metrics
            cursor.execute('''
                SELECT COUNT(*) as total_processing,
                       SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as successful_processing,
                       AVG(processing_time) as avg_processing_time
                FROM data_processing
                WHERE timestamp >= datetime('now', '-7 days')
            ''')
            processing_stats = cursor.fetchone()
            
            conn.close()
            
            # Format results
            most_used_sources = []
            for sources_json, count in source_usage:
                sources = json.loads(sources_json) if sources_json else []
                most_used_sources.append({
                    "sources": sources,
                    "count": count
                })
            
            trends = []
            for date, count in query_trends:
                trends.append({
                    "date": date,
                    "count": count
                })
            
            return {
                "total_queries": query_stats[0] or 0,
                "successful_queries": query_stats[1] or 0,
                "failed_queries": query_stats[2] or 0,
                "average_processing_time": query_stats[3] or 0.0,
                "most_used_sources": most_used_sources,
                "query_trends": trends,
                "data_processing": {
                    "total": processing_stats[0] or 0,
                    "successful": processing_stats[1] or 0,
                    "average_time": processing_stats[2] or 0.0
                },
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting metrics: {e}")
            return {
                "total_queries": 0,
                "successful_queries": 0,
                "failed_queries": 0,
                "average_processing_time": 0.0,
                "most_used_sources": [],
                "query_trends": [],
                "data_processing": {
                    "total": 0,
                    "successful": 0,
                    "average_time": 0.0
                },
                "timestamp": datetime.now().isoformat()
            }
    
    async def export_analytics(self) -> Dict[str, Any]:
        """Export all analytics data."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get all queries
            cursor.execute('SELECT * FROM queries ORDER BY timestamp DESC')
            queries = cursor.fetchall()
            
            # Get all data processing events
            cursor.execute('SELECT * FROM data_processing ORDER BY timestamp DESC')
            data_processing = cursor.fetchall()
            
            # Get all source registrations
            cursor.execute('SELECT * FROM source_registrations ORDER BY timestamp DESC')
            source_registrations = cursor.fetchall()
            
            conn.close()
            
            return {
                "queries": [
                    {
                        "id": row[0],
                        "query": row[1],
                        "sources": json.loads(row[2]) if row[2] else None,
                        "processing_time": row[3],
                        "success": bool(row[4]),
                        "error": row[5],
                        "timestamp": row[6]
                    }
                    for row in queries
                ],
                "data_processing": [
                    {
                        "id": row[0],
                        "data_type": row[1],
                        "processing_time": row[2],
                        "success": bool(row[3]),
                        "error": row[4],
                        "timestamp": row[5]
                    }
                    for row in data_processing
                ],
                "source_registrations": [
                    {
                        "id": row[0],
                        "source_name": row[1],
                        "source_type": row[2],
                        "success": bool(row[3]),
                        "error": row[4],
                        "timestamp": row[5]
                    }
                    for row in source_registrations
                ],
                "export_timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error exporting analytics: {e}")
            return {"error": str(e)}
