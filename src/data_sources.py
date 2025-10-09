"""
Data Sources Module

Handles integration with various data sources for living reproducibility:
- Climate data (NOAA, NASA GISS)
- AI research data (Papers With Code, Semantic Scholar, arXiv)
- Real-time data fetching and caching
"""

import requests
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass
from pathlib import Path
import json
import time
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)

@dataclass
class DataSource:
    """Represents a data source configuration"""
    name: str
    url: str
    update_frequency: str  # 'real-time', 'hourly', 'daily', 'weekly'
    last_update: Optional[datetime] = None
    status: str = 'unknown'  # 'active', 'error', 'unknown'
    data: Optional[Any] = None

@dataclass
class ClimateDataPoint:
    """Represents a climate data point"""
    timestamp: datetime
    value: float
    unit: str
    source: str
    uncertainty: Optional[float] = None

@dataclass
class AIDataPoint:
    """Represents an AI research data point"""
    timestamp: datetime
    model_name: str
    accuracy: float
    dataset: str
    paper_url: Optional[str] = None
    parameters: Optional[int] = None

class BaseDataSource(ABC):
    """Abstract base class for data sources"""
    
    def __init__(self, name: str, url: str, update_frequency: str = 'daily'):
        self.name = name
        self.url = url
        self.update_frequency = update_frequency
        self.last_update = None
        self.status = 'unknown'
        self.data = None
        self.logger = logging.getLogger(f"{__name__}.{name}")
    
    @abstractmethod
    def fetch_data(self) -> Any:
        """Fetch data from the source"""
        pass
    
    @abstractmethod
    def parse_data(self, raw_data: Any) -> Any:
        """Parse raw data into structured format"""
        pass
    
    def should_update(self) -> bool:
        """Check if data should be updated based on frequency"""
        if self.last_update is None:
            return True
        
        now = datetime.now()
        time_since_update = now - self.last_update
        
        if self.update_frequency == 'real-time':
            return True
        elif self.update_frequency == 'hourly':
            return time_since_update >= timedelta(hours=1)
        elif self.update_frequency == 'daily':
            return time_since_update >= timedelta(days=1)
        elif self.update_frequency == 'weekly':
            return time_since_update >= timedelta(weeks=1)
        
        return False
    
    def update(self) -> bool:
        """Update data from source"""
        try:
            if not self.should_update():
                return True
            
            self.logger.info(f"Updating data from {self.name}")
            raw_data = self.fetch_data()
            self.data = self.parse_data(raw_data)
            self.last_update = datetime.now()
            self.status = 'active'
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating {self.name}: {e}")
            self.status = 'error'
            return False

class NOAACO2Source(BaseDataSource):
    """NOAA Mauna Loa CO2 data source"""
    
    def __init__(self):
        super().__init__(
            name="NOAA Mauna Loa CO2",
            url="https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_weekly_mlo.txt",
            update_frequency="weekly"
        )
    
    def fetch_data(self) -> str:
        """Fetch CO2 data from NOAA"""
        response = requests.get(self.url, timeout=30)
        response.raise_for_status()
        return response.text
    
    def parse_data(self, raw_data: str) -> List[ClimateDataPoint]:
        """Parse NOAA CO2 data"""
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
                    
                    data_point = ClimateDataPoint(
                        timestamp=timestamp,
                        value=co2_ppm,
                        unit="ppm",
                        source="NOAA Mauna Loa",
                        uncertainty=None
                    )
                    data_points.append(data_point)
                    
                except (ValueError, IndexError) as e:
                    self.logger.warning(f"Could not parse CO2 data line: {line}, error: {e}")
                    continue
        
        return data_points

class NASAGISSSource(BaseDataSource):
    """NASA GISS temperature data source"""
    
    def __init__(self):
        super().__init__(
            name="NASA GISS Temperature",
            url="https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.txt",
            update_frequency="monthly"
        )
    
    def fetch_data(self) -> str:
        """Fetch temperature data from NASA GISS"""
        response = requests.get(self.url, timeout=30)
        response.raise_for_status()
        return response.text
    
    def parse_data(self, raw_data: str) -> List[ClimateDataPoint]:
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
                            
                            data_point = ClimateDataPoint(
                                timestamp=timestamp,
                                value=temp / 100.0,  # Convert to degrees
                                unit="°C",
                                source="NASA GISS",
                                uncertainty=None
                            )
                            data_points.append(data_point)
                            
                    except ValueError:
                        continue
                        
            except ValueError:
                continue
        
        return data_points

class PapersWithCodeSource(BaseDataSource):
    """Papers With Code ImageNet leaderboard source"""
    
    def __init__(self):
        super().__init__(
            name="Papers With Code ImageNet",
            url="https://paperswithcode.com/sota/image-classification-on-imagenet",
            update_frequency="daily"
        )
    
    def fetch_data(self) -> str:
        """Fetch ImageNet leaderboard from Papers With Code"""
        response = requests.get(self.url, timeout=30)
        response.raise_for_status()
        return response.text
    
    def parse_data(self, raw_data: str) -> List[AIDataPoint]:
        """Parse Papers With Code data (simplified)"""
        # This is a simplified parser - in practice, you'd use BeautifulSoup
        # to properly parse the HTML table
        
        data_points = []
        
        # For now, return some example data
        # TODO: Implement proper HTML parsing
        example_data = [
            AIDataPoint(
                timestamp=datetime.now(),
                model_name="EfficientNet-B7",
                accuracy=98.7,
                dataset="ImageNet",
                paper_url="https://arxiv.org/abs/1905.11946",
                parameters=66_000_000
            ),
            AIDataPoint(
                timestamp=datetime.now(),
                model_name="Vision Transformer",
                accuracy=99.0,
                dataset="ImageNet",
                paper_url="https://arxiv.org/abs/2010.11929",
                parameters=632_000_000
            )
        ]
        
        return example_data

class SemanticScholarSource(BaseDataSource):
    """Semantic Scholar API source for citation data"""
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__(
            name="Semantic Scholar",
            url="https://api.semanticscholar.org/graph/v1",
            update_frequency="daily"
        )
        self.api_key = api_key
    
    def fetch_data(self) -> Dict:
        """Fetch citation data from Semantic Scholar"""
        # This would implement actual API calls
        # For now, return example data
        return {
            "paper_id": "example",
            "citations": 1000,
            "title": "Example Paper"
        }
    
    def parse_data(self, raw_data: Dict) -> Dict:
        """Parse Semantic Scholar data"""
        return raw_data

class DataSourceRegistry:
    """Registry for managing all data sources"""
    
    def __init__(self):
        self.sources: Dict[str, BaseDataSource] = {}
        self.data_cache: Dict[str, Any] = {}
        self.logger = logging.getLogger(__name__)
        
        # Initialize default sources
        self._initialize_default_sources()
    
    def _initialize_default_sources(self):
        """Initialize default data sources"""
        # Climate sources
        self.sources['co2_noaa'] = NOAACO2Source()
        self.sources['temperature_nasa'] = NASAGISSSource()
        
        # AI sources
        self.sources['imagenet_pwc'] = PapersWithCodeSource()
        self.sources['semantic_scholar'] = SemanticScholarSource()
    
    def get_source(self, name: str) -> Optional[BaseDataSource]:
        """Get a data source by name"""
        return self.sources.get(name)
    
    def add_source(self, name: str, source: BaseDataSource):
        """Add a new data source"""
        self.sources[name] = source
    
    def update_all_sources(self) -> Dict[str, bool]:
        """Update all data sources"""
        results = {}
        
        for name, source in self.sources.items():
            try:
                success = source.update()
                results[name] = success
                
                if success:
                    self.data_cache[name] = source.data
                    
            except Exception as e:
                self.logger.error(f"Error updating source {name}: {e}")
                results[name] = False
        
        return results
    
    def get_data_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all data sources"""
        status = {}
        
        for name, source in self.sources.items():
            status[name] = {
                'status': source.status,
                'last_update': source.last_update.isoformat() if source.last_update else 'Never',
                'update_frequency': source.update_frequency,
                'data_points': len(source.data) if source.data else 0
            }
        
        return status
    
    def get_climate_data(self) -> Dict[str, List[ClimateDataPoint]]:
        """Get all climate data"""
        climate_data = {}
        
        for name, source in self.sources.items():
            if isinstance(source, (NOAACO2Source, NASAGISSSource)):
                if source.data:
                    climate_data[name] = source.data
        
        return climate_data
    
    def get_ai_data(self) -> Dict[str, List[AIDataPoint]]:
        """Get all AI data"""
        ai_data = {}
        
        for name, source in self.sources.items():
            if isinstance(source, (PapersWithCodeSource, SemanticScholarSource)):
                if source.data:
                    ai_data[name] = source.data
        
        return ai_data
    
    def link_paper_to_data(self, paper_data: Dict, analysis: Dict) -> Dict[str, Any]:
        """Link paper predictions to relevant data sources"""
        linked_data = {
            'climate_data': [],
            'ai_data': [],
            'status': 'success'
        }
        
        # Check if paper contains climate-related predictions
        if analysis.get('research_domain', '').lower() in ['climate', 'atmospheric', 'environmental']:
            climate_data = self.get_climate_data()
            
            for source_name, data_points in climate_data.items():
                linked_data['climate_data'].append({
                    'name': source_name,
                    'status': 'linked',
                    'data_points': len(data_points),
                    'latest_value': data_points[-1].value if data_points else None,
                    'latest_timestamp': data_points[-1].timestamp.isoformat() if data_points else None
                })
        
        # Check if paper contains AI-related predictions
        if analysis.get('research_domain', '').lower() in ['ai', 'machine learning', 'computer vision', 'deep learning']:
            ai_data = self.get_ai_data()
            
            for source_name, data_points in ai_data.items():
                linked_data['ai_data'].append({
                    'name': source_name,
                    'status': 'linked',
                    'data_points': len(data_points),
                    'latest_accuracy': data_points[-1].accuracy if data_points else None,
                    'latest_model': data_points[-1].model_name if data_points else None
                })
        
        return linked_data
    
    def get_latest_values(self) -> Dict[str, Any]:
        """Get latest values from all sources"""
        latest_values = {}
        
        for name, source in self.sources.items():
            if source.data:
                if isinstance(source, (NOAACO2Source, NASAGISSSource)):
                    # Climate data
                    latest_point = source.data[-1] if source.data else None
                    if latest_point:
                        latest_values[name] = {
                            'value': latest_point.value,
                            'unit': latest_point.unit,
                            'timestamp': latest_point.timestamp.isoformat()
                        }
                
                elif isinstance(source, (PapersWithCodeSource, SemanticScholarSource)):
                    # AI data
                    latest_point = source.data[-1] if source.data else None
                    if latest_point:
                        latest_values[name] = {
                            'accuracy': latest_point.accuracy,
                            'model': latest_point.model_name,
                            'timestamp': latest_point.timestamp.isoformat()
                        }
        
        return latest_values
