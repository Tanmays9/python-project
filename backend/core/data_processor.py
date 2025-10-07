"""
Data Processing Pipeline

This module handles unstructured data processing, summarization,
and content generation using LLM capabilities.
"""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from pathlib import Path
import pandas as pd
import numpy as np
from dataclasses import dataclass
import openai
from transformers import pipeline
import re

logger = logging.getLogger(__name__)

@dataclass
class ProcessingResult:
    """Result of data processing operation."""
    success: bool
    data: Any
    metadata: Dict[str, Any]
    error: Optional[str] = None

class TextProcessor:
    """Handles text processing and analysis."""
    
    def __init__(self):
        self.sentiment_analyzer = pipeline("sentiment-analysis")
        self.summarizer = pipeline("summarization")
        
    def extract_keywords(self, text: str, max_keywords: int = 10) -> List[str]:
        """Extract keywords from text using simple frequency analysis."""
        # Clean and tokenize text
        text = re.sub(r'[^\w\s]', '', text.lower())
        words = text.split()
        
        # Remove stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these',
            'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him',
            'her', 'us', 'them'
        }
        
        # Count word frequencies
        word_freq = {}
        for word in words:
            if word not in stop_words and len(word) > 2:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Sort by frequency and return top keywords
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:max_keywords]]
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment of text."""
        try:
            result = self.sentiment_analyzer(text)
            return {
                'label': result[0]['label'],
                'score': result[0]['score'],
                'confidence': 'high' if result[0]['score'] > 0.8 else 'medium' if result[0]['score'] > 0.6 else 'low'
            }
        except Exception as e:
            logger.error(f"Sentiment analysis error: {e}")
            return {'label': 'neutral', 'score': 0.5, 'confidence': 'low'}
    
    def summarize_text(self, text: str, max_length: int = 150) -> str:
        """Summarize text using transformer model."""
        try:
            if len(text.split()) < 50:
                return text  # Too short to summarize
            
            summary = self.summarizer(text, max_length=max_length, min_length=30, do_sample=False)
            return summary[0]['summary_text']
        except Exception as e:
            logger.error(f"Text summarization error: {e}")
            return text[:max_length] + "..." if len(text) > max_length else text

class DataProcessor:
    """Main data processing class."""
    
    def __init__(self, openai_api_key: str):
        self.openai_client = openai.OpenAI(api_key=openai_api_key)
        self.text_processor = TextProcessor()
        
    async def process_unstructured_data(self, data: Union[str, Dict, List], data_type: str = "text") -> ProcessingResult:
        """Process unstructured data and generate insights."""
        try:
            if data_type == "text":
                return await self._process_text_data(data)
            elif data_type == "json":
                return await self._process_json_data(data)
            elif data_type == "csv":
                return await self._process_csv_data(data)
            else:
                return ProcessingResult(
                    success=False,
                    data=None,
                    metadata={},
                    error=f"Unsupported data type: {data_type}"
                )
        except Exception as e:
            logger.error(f"Data processing error: {e}")
            return ProcessingResult(
                success=False,
                data=None,
                metadata={'error': str(e)},
                error=str(e)
            )
    
    async def _process_text_data(self, text: str) -> ProcessingResult:
        """Process text data."""
        # Extract keywords
        keywords = self.text_processor.extract_keywords(text)
        
        # Analyze sentiment
        sentiment = self.text_processor.analyze_sentiment(text)
        
        # Generate summary
        summary = self.text_processor.summarize_text(text)
        
        # Generate AI insights
        insights = await self._generate_insights(text, keywords, sentiment)
        
        return ProcessingResult(
            success=True,
            data={
                'original_text': text,
                'summary': summary,
                'keywords': keywords,
                'sentiment': sentiment,
                'insights': insights,
                'word_count': len(text.split()),
                'character_count': len(text)
            },
            metadata={
                'processed_at': datetime.now().isoformat(),
                'processing_type': 'text_analysis'
            }
        )
    
    async def _process_json_data(self, json_data: Dict[str, Any]) -> ProcessingResult:
        """Process JSON data."""
        # Convert to text for analysis
        text_content = json.dumps(json_data, indent=2)
        
        # Process as text
        text_result = await self._process_text_data(text_content)
        
        # Add JSON-specific analysis
        json_analysis = {
            'structure': self._analyze_json_structure(json_data),
            'keys': list(json_data.keys()) if isinstance(json_data, dict) else [],
            'data_types': self._analyze_data_types(json_data)
        }
        
        return ProcessingResult(
            success=True,
            data={
                **text_result.data,
                'json_analysis': json_analysis,
                'original_json': json_data
            },
            metadata={
                **text_result.metadata,
                'processing_type': 'json_analysis'
            }
        )
    
    async def _process_csv_data(self, csv_data: Union[str, pd.DataFrame]) -> ProcessingResult:
        """Process CSV data."""
        if isinstance(csv_data, str):
            df = pd.read_csv(csv_data)
        else:
            df = csv_data
        
        # Basic statistics
        stats = {
            'rows': len(df),
            'columns': len(df.columns),
            'column_names': df.columns.tolist(),
            'data_types': df.dtypes.to_dict(),
            'missing_values': df.isnull().sum().to_dict(),
            'numeric_summary': df.describe().to_dict() if len(df.select_dtypes(include=[np.number]).columns) > 0 else {}
        }
        
        # Generate insights
        insights = await self._generate_csv_insights(df, stats)
        
        return ProcessingResult(
            success=True,
            data={
                'statistics': stats,
                'insights': insights,
                'sample_data': df.head(5).to_dict('records')
            },
            metadata={
                'processed_at': datetime.now().isoformat(),
                'processing_type': 'csv_analysis'
            }
        )
    
    def _analyze_json_structure(self, data: Any, depth: int = 0) -> Dict[str, Any]:
        """Analyze JSON structure recursively."""
        if depth > 5:  # Prevent infinite recursion
            return {'type': 'deep_object', 'depth': depth}
        
        if isinstance(data, dict):
            structure = {
                'type': 'object',
                'keys': list(data.keys()),
                'nested_structures': {}
            }
            for key, value in data.items():
                structure['nested_structures'][key] = self._analyze_json_structure(value, depth + 1)
            return structure
        elif isinstance(data, list):
            if data:
                return {
                    'type': 'array',
                    'length': len(data),
                    'item_type': self._analyze_json_structure(data[0], depth + 1)
                }
            else:
                return {'type': 'empty_array'}
        else:
            return {'type': type(data).__name__}
    
    def _analyze_data_types(self, data: Any) -> Dict[str, int]:
        """Analyze data types in JSON structure."""
        type_counts = {}
        
        def count_types(obj):
            if isinstance(obj, dict):
                for value in obj.values():
                    count_types(value)
            elif isinstance(obj, list):
                for item in obj:
                    count_types(item)
            else:
                type_name = type(obj).__name__
                type_counts[type_name] = type_counts.get(type_name, 0) + 1
        
        count_types(data)
        return type_counts
    
    async def _generate_csv_insights(self, df: pd.DataFrame, stats: Dict[str, Any]) -> str:
        """Generate insights for CSV data."""
        prompt = f"""
Analyze the following CSV data statistics and provide key insights:

Statistics:
{json.dumps(stats, indent=2)}

Please provide:
1. Key patterns or trends
2. Data quality observations
3. Potential use cases
4. Recommendations for further analysis
        """
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a data analyst expert."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.5
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error generating CSV insights: {e}")
            return f"Unable to generate insights: {str(e)}"
    
    async def _generate_insights(self, text: str, keywords: List[str], sentiment: Dict[str, Any]) -> str:
        """Generate AI-powered insights from text data."""
        prompt = f"""
Analyze the following text and provide insights:

Text: {text[:1000]}...
Keywords: {', '.join(keywords)}
Sentiment: {sentiment['label']} (confidence: {sentiment['confidence']})

Please provide:
1. Main themes and topics
2. Key insights and patterns
3. Potential implications
4. Recommendations for action
        """
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an expert at analyzing text and extracting insights."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=600,
                temperature=0.6
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            return f"Unable to generate insights: {str(e)}"
    
    async def generate_report(self, processed_data: Dict[str, Any], report_type: str = "summary") -> str:
        """Generate formatted report from processed data."""
        report_templates = {
            "summary": """
# Data Analysis Report

## Overview
{overview}

## Key Findings
{findings}

## Insights
{insights}

## Recommendations
{recommendations}

Generated on: {timestamp}
            """,
            "detailed": """
# Detailed Data Analysis Report

## Executive Summary
{summary}

## Data Statistics
{statistics}

## Analysis Results
{analysis}

## Key Insights
{insights}

## Recommendations
{recommendations}

## Technical Details
{technical_details}

Generated on: {timestamp}
            """
        }
        
        template = report_templates.get(report_type, report_templates["summary"])
        
        # Generate report content using AI
        report_content = await self._generate_report_content(processed_data, report_type)
        
        # Format report
        formatted_report = template.format(
            **report_content,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        
        return formatted_report
    
    async def _generate_report_content(self, data: Dict[str, Any], report_type: str) -> Dict[str, str]:
        """Generate report content using AI."""
        prompt = f"""
Generate a comprehensive {report_type} report based on the following processed data:

{json.dumps(data, indent=2)}

Please provide:
- Overview/Summary
- Key Findings
- Insights
- Recommendations
- Technical Details (for detailed reports)
        """
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an expert at creating data analysis reports."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.5
            )
            
            # Parse response into sections
            content = response.choices[0].message.content
            sections = self._parse_report_sections(content)
            
            return sections
            
        except Exception as e:
            logger.error(f"Error generating report content: {e}")
            return {
                "overview": "Report generation failed",
                "findings": "Unable to generate findings",
                "insights": "Unable to generate insights",
                "recommendations": "Unable to generate recommendations"
            }
    
    def _parse_report_sections(self, content: str) -> Dict[str, str]:
        """Parse AI-generated content into report sections."""
        sections = {}
        current_section = "overview"
        current_content = []
        
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('#') or line.lower().startswith(('overview', 'summary', 'findings', 'insights', 'recommendations')):
                if current_content:
                    sections[current_section] = '\n'.join(current_content)
                current_section = line.lower().replace('#', '').replace(':', '').strip()
                current_content = []
            else:
                current_content.append(line)
        
        if current_content:
            sections[current_section] = '\n'.join(current_content)
        
        return sections

# Utility functions
async def create_data_processor(openai_api_key: str) -> DataProcessor:
    """Create and initialize data processor."""
    return DataProcessor(openai_api_key)

def validate_data(data: Any, data_type: str) -> tuple[bool, str]:
    """Validate data before processing."""
    if data_type == "text" and not isinstance(data, str):
        return False, "Text data must be a string"
    elif data_type == "json" and not isinstance(data, (dict, list)):
        return False, "JSON data must be a dictionary or list"
    elif data_type == "csv" and not isinstance(data, (str, pd.DataFrame)):
        return False, "CSV data must be a string path or DataFrame"
    
    return True, "Valid data"
