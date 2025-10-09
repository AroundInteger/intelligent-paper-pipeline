"""
Data Parsers Module

Handles parsing of data from various sources:
- NOAA CO2 data
- NASA GISS temperature data
- Papers With Code data
- Semantic Scholar data
"""

import re
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd

logger = logging.getLogger(__name__)

def parse_noaa_co2(raw_data: str) -> List[Dict[str, Any]]:
    """Parse NOAA Mauna Loa CO2 data"""
    data_points = []
    lines = [line for line in raw_data.split('\n') if not line.startswith('#') and line.strip()]
    
    for line in lines:
        parts = line.split()
        if len(parts) >= 5:
            try:
                year = int(parts[0])
                month = int(parts[1])
                day = int(parts[2])
                decimal_year = float(parts[3])
                co2_ppm = float(parts[4])
                
                timestamp = datetime(year, month, day)
                
                data_points.append({
                    'timestamp': timestamp,
                    'value': co2_ppm,
                    'unit': 'ppm',
                    'source': 'NOAA Mauna Loa',
                    'decimal_year': decimal_year
                })
                
            except (ValueError, IndexError) as e:
                logger.warning(f"Could not parse CO2 data line: {line}, error: {e}")
                continue
    
    return data_points

def parse_giss_temperature(raw_data: str) -> List[Dict[str, Any]]:
    """Parse NASA GISS temperature data"""
    data_points = []
    lines = raw_data.split('\n')
    
    for line in lines:
        if line.startswith('Year') or not line.strip() or line.startswith('----'):
            continue
        
        parts = line.split()
        if len(parts) < 14:
            continue
        
        try:
            year = int(parts[0])
            if year < 1880:
                continue
            
            # Parse monthly anomalies
            for month_idx, temp_str in enumerate(parts[1:13], 1):
                try:
                    temp = float(temp_str)
                    if temp != -999:  # Missing data flag
                        timestamp = datetime(year, month_idx, 1)
                        
                        data_points.append({
                            'timestamp': timestamp,
                            'value': temp / 100.0,  # Convert to degrees
                            'unit': '°C',
                            'source': 'NASA GISS',
                            'year': year,
                            'month': month_idx
                        })
                        
                except ValueError:
                    continue
                    
        except ValueError:
            continue
    
    return data_points

def parse_papers_with_code(raw_data: str) -> List[Dict[str, Any]]:
    """Parse Papers With Code data (simplified)"""
    # This is a simplified parser - in practice, you'd use BeautifulSoup
    # to properly parse the HTML table
    
    data_points = []
    
    # For now, return some example data
    # TODO: Implement proper HTML parsing
    example_data = [
        {
            'timestamp': datetime.now(),
            'model_name': 'EfficientNet-B7',
            'accuracy': 98.7,
            'dataset': 'ImageNet',
            'paper_url': 'https://arxiv.org/abs/1905.11946',
            'parameters': 66_000_000
        },
        {
            'timestamp': datetime.now(),
            'model_name': 'Vision Transformer',
            'accuracy': 99.0,
            'dataset': 'ImageNet',
            'paper_url': 'https://arxiv.org/abs/2010.11929',
            'parameters': 632_000_000
        }
    ]
    
    return example_data

def parse_semantic_scholar(raw_data: Dict) -> Dict[str, Any]:
    """Parse Semantic Scholar API response"""
    return {
        'paper_id': raw_data.get('paperId', ''),
        'title': raw_data.get('title', ''),
        'authors': [author.get('name', '') for author in raw_data.get('authors', [])],
        'year': raw_data.get('year', 0),
        'citations': raw_data.get('citationCount', 0),
        'abstract': raw_data.get('abstract', '')
    }

def validate_data_point(data_point: Dict[str, Any]) -> bool:
    """Validate a data point has required fields"""
    required_fields = ['timestamp', 'value', 'unit', 'source']
    return all(field in data_point for field in required_fields)

def format_timestamp(timestamp: datetime) -> str:
    """Format timestamp for display"""
    return timestamp.strftime('%Y-%m-%d %H:%M:%S')

def extract_doi_from_text(text: str) -> List[str]:
    """Extract DOIs from text"""
    doi_pattern = r'10\.\d+/[^\s]+'
    return re.findall(doi_pattern, text)

def extract_zenodo_links(text: str) -> List[str]:
    """Extract Zenodo links from text"""
    zenodo_patterns = [
        r'10\.5281/zenodo\.\d+',
        r'zenodo\.org/record/(\d+)',
        r'zenodo\.org/records/(\d+)'
    ]
    
    links = []
    for pattern in zenodo_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        links.extend(matches)
    
    return list(set(links))  # Remove duplicates
