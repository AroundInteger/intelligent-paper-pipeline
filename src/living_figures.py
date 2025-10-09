"""
Living Figures Module

Handles generation of dynamic, updating figures for living reproducibility:
- Real-time data visualization
- Interactive figure generation
- Automatic updates and notifications
- HTML template generation
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import logging
from pathlib import Path
import json
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class LivingFigure:
    """Represents a living figure that updates automatically"""
    id: str
    title: str
    figure_type: str  # 'line', 'scatter', 'bar', 'heatmap', 'sankey'
    data_source: str
    update_frequency: str
    last_update: datetime
    html_content: str
    metadata: Dict[str, Any]

class LivingFigureGenerator:
    """Generates and manages living figures"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.figures: Dict[str, LivingFigure] = {}
        self.templates_dir = Path("templates")
        self.templates_dir.mkdir(exist_ok=True)
    
    def create_climate_figure(self, data_type: str, data_points: List, predictions: List = None) -> LivingFigure:
        """Create a climate-related living figure"""
        
        if data_type == "temperature":
            return self._create_temperature_figure(data_points, predictions)
        elif data_type == "co2":
            return self._create_co2_figure(data_points, predictions)
        elif data_type == "sea_level":
            return self._create_sea_level_figure(data_points, predictions)
        else:
            raise ValueError(f"Unknown climate data type: {data_type}")
    
    def create_ai_figure(self, data_type: str, data_points: List, predictions: List = None) -> LivingFigure:
        """Create an AI-related living figure"""
        
        if data_type == "imagenet_accuracy":
            return self._create_imagenet_accuracy_figure(data_points, predictions)
        elif data_type == "citation_network":
            return self._create_citation_network_figure(data_points, predictions)
        elif data_type == "architecture_evolution":
            return self._create_architecture_evolution_figure(data_points, predictions)
        else:
            raise ValueError(f"Unknown AI data type: {data_type}")
    
    def _create_temperature_figure(self, data_points: List, predictions: List = None) -> LivingFigure:
        """Create temperature evolution figure"""
        
        # Convert data points to DataFrame
        df = pd.DataFrame([
            {
                'date': point.timestamp,
                'temperature': point.value,
                'source': point.source
            }
            for point in data_points
        ])
        
        # Create figure
        fig = go.Figure()
        
        # Add observed data
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['temperature'],
            mode='lines+markers',
            name='Observed Temperature',
            line=dict(color='blue', width=2),
            marker=dict(size=4)
        ))
        
        # Add predictions if available
        if predictions:
            for i, pred in enumerate(predictions):
                fig.add_trace(go.Scatter(
                    x=[pred.get('start_date', df['date'].min()), pred.get('end_date', df['date'].max())],
                    y=[pred.get('value', 0), pred.get('value', 0)],
                    mode='lines',
                    name=f"Prediction {i+1}",
                    line=dict(color='red', width=2, dash='dash')
                ))
        
        # Update layout
        fig.update_layout(
            title="Global Surface Temperature Anomaly (Living Figure)",
            xaxis_title="Year",
            yaxis_title="Temperature Anomaly (°C)",
            hovermode='x unified',
            template='plotly_white',
            annotations=[
                dict(
                    x=0.02, y=0.98,
                    xref='paper', yref='paper',
                    text=f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                    showarrow=False,
                    font=dict(size=10, color='gray')
                )
            ]
        )
        
        # Convert to HTML
        html_content = fig.to_html(include_plotlyjs='cdn', div_id="temperature-figure")
        
        return LivingFigure(
            id="temperature_evolution",
            title="Global Surface Temperature Anomaly",
            figure_type="line",
            data_source="NASA GISS",
            update_frequency="monthly",
            last_update=datetime.now(),
            html_content=html_content,
            metadata={
                "data_points": len(data_points),
                "latest_value": data_points[-1].value if data_points else None,
                "latest_date": data_points[-1].timestamp.isoformat() if data_points else None
            }
        )
    
    def _create_co2_figure(self, data_points: List, predictions: List = None) -> LivingFigure:
        """Create CO2 concentration figure"""
        
        # Convert data points to DataFrame
        df = pd.DataFrame([
            {
                'date': point.timestamp,
                'co2_ppm': point.value,
                'source': point.source
            }
            for point in data_points
        ])
        
        # Create figure
        fig = go.Figure()
        
        # Add observed data
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['co2_ppm'],
            mode='lines+markers',
            name='Observed CO₂',
            line=dict(color='green', width=2),
            marker=dict(size=3)
        ))
        
        # Add predictions if available
        if predictions:
            for i, pred in enumerate(predictions):
                fig.add_trace(go.Scatter(
                    x=[pred.get('start_date', df['date'].min()), pred.get('end_date', df['date'].max())],
                    y=[pred.get('value', 0), pred.get('value', 0)],
                    mode='lines',
                    name=f"Scenario {chr(65+i)}",  # A, B, C
                    line=dict(color='orange', width=2, dash='dash')
                ))
        
        # Add horizontal line for 400 ppm milestone
        fig.add_hline(y=400, line_dash="dot", line_color="red", 
                     annotation_text="400 ppm milestone", annotation_position="top right")
        
        # Update layout
        fig.update_layout(
            title="Atmospheric CO₂ Concentration at Mauna Loa (Living Figure)",
            xaxis_title="Year",
            yaxis_title="CO₂ Concentration (ppm)",
            hovermode='x unified',
            template='plotly_white',
            annotations=[
                dict(
                    x=0.02, y=0.98,
                    xref='paper', yref='paper',
                    text=f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                    showarrow=False,
                    font=dict(size=10, color='gray')
                )
            ]
        )
        
        # Convert to HTML
        html_content = fig.to_html(include_plotlyjs='cdn', div_id="co2-figure")
        
        return LivingFigure(
            id="co2_concentration",
            title="Atmospheric CO₂ Concentration",
            figure_type="line",
            data_source="NOAA Mauna Loa",
            update_frequency="weekly",
            last_update=datetime.now(),
            html_content=html_content,
            metadata={
                "data_points": len(data_points),
                "latest_value": data_points[-1].value if data_points else None,
                "latest_date": data_points[-1].timestamp.isoformat() if data_points else None
            }
        )
    
    def _create_imagenet_accuracy_figure(self, data_points: List, predictions: List = None) -> LivingFigure:
        """Create ImageNet accuracy evolution figure"""
        
        # Convert data points to DataFrame
        df = pd.DataFrame([
            {
                'date': point.timestamp,
                'accuracy': point.accuracy,
                'model': point.model_name,
                'parameters': point.parameters
            }
            for point in data_points
        ])
        
        # Create figure
        fig = go.Figure()
        
        # Add accuracy evolution
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['accuracy'],
            mode='lines+markers',
            name='ImageNet Top-5 Accuracy',
            line=dict(color='purple', width=2),
            marker=dict(size=6),
            text=df['model'],
            hovertemplate='<b>%{text}</b><br>Date: %{x}<br>Accuracy: %{y:.2f}%<extra></extra>'
        ))
        
        # Add human performance line
        fig.add_hline(y=95, line_dash="dot", line_color="red", 
                     annotation_text="Human Performance (~95%)", annotation_position="top right")
        
        # Update layout
        fig.update_layout(
            title="ImageNet Classification Accuracy Evolution (Living Figure)",
            xaxis_title="Year",
            yaxis_title="Top-5 Accuracy (%)",
            hovermode='x unified',
            template='plotly_white',
            yaxis=dict(range=[80, 100]),
            annotations=[
                dict(
                    x=0.02, y=0.98,
                    xref='paper', yref='paper',
                    text=f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                    showarrow=False,
                    font=dict(size=10, color='gray')
                )
            ]
        )
        
        # Convert to HTML
        html_content = fig.to_html(include_plotlyjs='cdn', div_id="imagenet-figure")
        
        return LivingFigure(
            id="imagenet_accuracy",
            title="ImageNet Classification Accuracy",
            figure_type="line",
            data_source="Papers With Code",
            update_frequency="daily",
            last_update=datetime.now(),
            html_content=html_content,
            metadata={
                "data_points": len(data_points),
                "latest_accuracy": data_points[-1].accuracy if data_points else None,
                "latest_model": data_points[-1].model_name if data_points else None
            }
        )
    
    def _create_citation_network_figure(self, data_points: List, predictions: List = None) -> LivingFigure:
        """Create citation network visualization"""
        
        # This would be a more complex network visualization
        # For now, create a simple bar chart of citation counts over time
        
        # Convert data points to DataFrame
        df = pd.DataFrame([
            {
                'year': point.timestamp.year if hasattr(point, 'timestamp') else 2024,
                'citations': point.citations if hasattr(point, 'citations') else 0,
                'paper': point.title if hasattr(point, 'title') else f"Paper {i}"
            }
            for i, point in enumerate(data_points)
        ])
        
        # Create figure
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=df['year'],
            y=df['citations'],
            name='Citations per Year',
            marker_color='lightblue'
        ))
        
        # Update layout
        fig.update_layout(
            title="Citation Network Growth (Living Figure)",
            xaxis_title="Year",
            yaxis_title="Number of Citations",
            template='plotly_white',
            annotations=[
                dict(
                    x=0.02, y=0.98,
                    xref='paper', yref='paper',
                    text=f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                    showarrow=False,
                    font=dict(size=10, color='gray')
                )
            ]
        )
        
        # Convert to HTML
        html_content = fig.to_html(include_plotlyjs='cdn', div_id="citations-figure")
        
        return LivingFigure(
            id="citation_network",
            title="Citation Network Growth",
            figure_type="bar",
            data_source="Semantic Scholar",
            update_frequency="daily",
            last_update=datetime.now(),
            html_content=html_content,
            metadata={
                "data_points": len(data_points),
                "total_citations": sum(df['citations']) if not df.empty else 0
            }
        )
    
    def _create_architecture_evolution_figure(self, data_points: List, predictions: List = None) -> LivingFigure:
        """Create architecture evolution figure"""
        
        # This would show the evolution of neural network architectures
        # For now, create a simple timeline
        
        # Convert data points to DataFrame
        df = pd.DataFrame([
            {
                'year': point.timestamp.year,
                'model': point.model_name,
                'parameters': point.parameters,
                'accuracy': point.accuracy
            }
            for point in data_points
        ])
        
        # Create figure
        fig = go.Figure()
        
        # Add parameter count over time
        fig.add_trace(go.Scatter(
            x=df['year'],
            y=df['parameters'],
            mode='markers+lines',
            name='Model Parameters',
            line=dict(color='blue', width=2),
            marker=dict(size=8),
            text=df['model'],
            hovertemplate='<b>%{text}</b><br>Year: %{x}<br>Parameters: %{y:,}<extra></extra>'
        ))
        
        # Update layout
        fig.update_layout(
            title="Neural Architecture Evolution (Living Figure)",
            xaxis_title="Year",
            yaxis_title="Number of Parameters",
            template='plotly_white',
            yaxis_type="log",
            annotations=[
                dict(
                    x=0.02, y=0.98,
                    xref='paper', yref='paper',
                    text=f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                    showarrow=False,
                    font=dict(size=10, color='gray')
                )
            ]
        )
        
        # Convert to HTML
        html_content = fig.to_html(include_plotlyjs='cdn', div_id="architecture-figure")
        
        return LivingFigure(
            id="architecture_evolution",
            title="Neural Architecture Evolution",
            figure_type="scatter",
            data_source="Papers With Code",
            update_frequency="daily",
            last_update=datetime.now(),
            html_content=html_content,
            metadata={
                "data_points": len(data_points),
                "latest_model": data_points[-1].model_name if data_points else None
            }
        )
    
    def create_interactive_site(self, paper_data: Dict, analysis: Dict, linked_data: Dict) -> Dict[str, Any]:
        """Create an interactive website from paper data"""
        
        # Generate HTML content
        html_content = self._generate_interactive_html(paper_data, analysis, linked_data)
        
        # Save to file
        output_path = Path("output") / f"interactive_paper_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        output_path.parent.mkdir(exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return {
            'url': str(output_path.absolute()),
            'file_path': str(output_path),
            'title': paper_data.get('structure', {}).get('title', 'Interactive Paper'),
            'created_at': datetime.now().isoformat()
        }
    
    def _generate_interactive_html(self, paper_data: Dict, analysis: Dict, linked_data: Dict) -> str:
        """Generate interactive HTML content"""
        
        title = paper_data.get('structure', {}).get('title', 'Interactive Paper')
        abstract = paper_data.get('structure', {}).get('abstract', 'No abstract available')
        
        html_template = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    max-width: 1200px;
                    margin: 0 auto;
                    padding: 20px;
                    line-height: 1.6;
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px;
                    border-radius: 10px;
                    margin-bottom: 30px;
                }}
                .section {{
                    margin: 30px 0;
                    padding: 20px;
                    border: 1px solid #e0e0e0;
                    border-radius: 8px;
                }}
                .figure-container {{
                    margin: 20px 0;
                    padding: 20px;
                    background: #f9f9f9;
                    border-radius: 8px;
                }}
                .prediction {{
                    background: #e8f4fd;
                    padding: 15px;
                    margin: 10px 0;
                    border-left: 4px solid #2196F3;
                    border-radius: 4px;
                }}
                .data-source {{
                    background: #f0f8e8;
                    padding: 10px;
                    margin: 5px 0;
                    border-radius: 4px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{title}</h1>
                <p><strong>Interactive Paper Experience</strong> - Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
            </div>
            
            <div class="section">
                <h2>📄 Abstract</h2>
                <p>{abstract}</p>
            </div>
            
            <div class="section">
                <h2>🧠 AI Analysis</h2>
                <p><strong>Research Domain:</strong> {analysis.get('research_domain', 'Unknown')}</p>
                <p><strong>Confidence Score:</strong> {analysis.get('confidence_score', 0):.2f}</p>
                
                <h3>Key Findings:</h3>
                <ul>
                    {''.join([f'<li>{finding}</li>' for finding in analysis.get('key_findings', [])])}
                </ul>
            </div>
            
            <div class="section">
                <h2>📊 Extracted Predictions</h2>
                {''.join([f'<div class="prediction"><strong>{pred.get("description", "Unknown")}</strong><br>Value: {pred.get("value", "N/A")}<br>Timeframe: {pred.get("timeframe", "N/A")}</div>' for pred in analysis.get('predictions', [])])}
            </div>
            
            <div class="section">
                <h2>🔗 Linked Data Sources</h2>
                <h3>Climate Data:</h3>
                {''.join([f'<div class="data-source"><strong>{source["name"]}</strong> - Status: {source["status"]}<br>Data Points: {source.get("data_points", 0)}<br>Latest Value: {source.get("latest_value", "N/A")}</div>' for source in linked_data.get('climate_data', [])])}
                
                <h3>AI Data:</h3>
                {''.join([f'<div class="data-source"><strong>{source["name"]}</strong> - Status: {source["status"]}<br>Data Points: {source.get("data_points", 0)}<br>Latest Model: {source.get("latest_model", "N/A")}</div>' for source in linked_data.get('ai_data', [])])}
            </div>
            
            <div class="section">
                <h2>📈 Living Figures</h2>
                <p>Interactive figures that update automatically with new data:</p>
                <div id="figures-container">
                    <p><em>Living figures will be loaded here...</em></p>
                </div>
            </div>
            
            <div class="section">
                <h2>ℹ️ About This Interactive Experience</h2>
                <p>This interactive paper was generated using the Intelligent Paper Pipeline, which transforms static scientific PDFs into living, interactive research experiences. The figures above update automatically as new data becomes available, enabling continuous validation of scientific predictions.</p>
                <p><strong>Generated by:</strong> Intelligent Paper Pipeline v0.1.0</p>
                <p><strong>Last Updated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
        </body>
        </html>
        """
        
        return html_template
    
    def update_figure(self, figure_id: str, new_data: List) -> bool:
        """Update an existing living figure with new data"""
        
        if figure_id not in self.figures:
            self.logger.error(f"Figure {figure_id} not found")
            return False
        
        try:
            figure = self.figures[figure_id]
            
            # Regenerate figure with new data
            if figure.figure_type == "line":
                # Update line figure
                pass
            elif figure.figure_type == "bar":
                # Update bar figure
                pass
            
            figure.last_update = datetime.now()
            figure.metadata["data_points"] = len(new_data)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating figure {figure_id}: {e}")
            return False
    
    def get_figure_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all living figures"""
        status = {}
        
        for figure_id, figure in self.figures.items():
            status[figure_id] = {
                "title": figure.title,
                "type": figure.figure_type,
                "data_source": figure.data_source,
                "update_frequency": figure.update_frequency,
                "last_update": figure.last_update.isoformat(),
                "data_points": figure.metadata.get("data_points", 0)
            }
        
        return status
