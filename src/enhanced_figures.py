"""
Enhanced Living Figures with Standardized Quality and Time Series Analysis

This module provides high-quality, standardized figures with:
- Consistent styling and formatting
- Time series trend analysis
- Statistical significance testing
- Multiple time periods for comparison
- Professional scientific visualization standards
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

from .living_figures import LivingFigure

class EnhancedFigureGenerator:
    """Enhanced figure generator with standardized quality and time series analysis"""
    
    # Standardized color schemes
    COLOR_SCHEMES = {
        'climate': {
            'primary': '#1f77b4',      # Blue
            'secondary': '#ff7f0e',    # Orange
            'tertiary': '#2ca02c',     # Green
            'accent': '#d62728',       # Red
            'neutral': '#7f7f7f'       # Gray
        },
        'ai': {
            'primary': '#9467bd',      # Purple
            'secondary': '#8c564b',    # Brown
            'tertiary': '#e377c2',     # Pink
            'accent': '#17becf',       # Cyan
            'neutral': '#bcbd22'       # Olive
        }
    }
    
    # Standardized figure dimensions
    FIGURE_DIMENSIONS = {
        'standard': {'width': 1000, 'height': 600},
        'wide': {'width': 1200, 'height': 500},
        'tall': {'width': 800, 'height': 800},
        'square': {'width': 800, 'height': 800}
    }
    
    def __init__(self):
        self.standard_template = 'plotly_white'
    
    def create_standardized_climate_figure(self, data_type: str, data_points: List, 
                                         predictions: List = None, 
                                         time_periods: List[str] = None) -> LivingFigure:
        """Create standardized climate figure with time series analysis"""
        
        if not data_points or len(data_points) < 2:
            raise ValueError("Need at least 2 data points for time series analysis")
        
        # Convert to DataFrame
        df = self._prepare_dataframe(data_points)
        
        # Analyze time periods
        time_analysis = self._analyze_time_periods(df, time_periods)
        
        # Create figure based on data type
        if data_type == "temperature":
            return self._create_enhanced_temperature_figure(df, predictions, time_analysis)
        elif data_type == "co2":
            return self._create_enhanced_co2_figure(df, predictions, time_analysis)
        elif data_type == "sea_level":
            return self._create_enhanced_sea_level_figure(df, predictions, time_analysis)
        else:
            raise ValueError(f"Unknown climate data type: {data_type}")
    
    def create_standardized_ai_figure(self, data_type: str, data_points: List,
                                    predictions: List = None,
                                    time_periods: List[str] = None) -> LivingFigure:
        """Create standardized AI figure with time series analysis"""
        
        if not data_points or len(data_points) < 2:
            raise ValueError("Need at least 2 data points for time series analysis")
        
        # Convert to DataFrame
        df = self._prepare_ai_dataframe(data_points)
        
        # Analyze time periods
        time_analysis = self._analyze_time_periods(df, time_periods)
        
        # Create figure based on data type
        if data_type == "imagenet_accuracy":
            return self._create_enhanced_imagenet_figure(df, predictions, time_analysis)
        elif data_type == "citation_network":
            return self._create_enhanced_citation_figure(df, predictions, time_analysis)
        elif data_type == "architecture_evolution":
            return self._create_enhanced_architecture_figure(df, predictions, time_analysis)
        else:
            raise ValueError(f"Unknown AI data type: {data_type}")
    
    def _prepare_dataframe(self, data_points: List) -> pd.DataFrame:
        """Prepare standardized DataFrame from data points"""
        df = pd.DataFrame([
            {
                'date': point.timestamp,
                'value': point.value,
                'source': point.source,
                'year': point.timestamp.year,
                'month': point.timestamp.month,
                'day': point.timestamp.day
            }
            for point in data_points
        ])
        
        df = df.sort_values('date').reset_index(drop=True)
        df['days_since_start'] = (df['date'] - df['date'].min()).dt.days
        df['years_since_start'] = df['days_since_start'] / 365.25
        
        return df
    
    def _prepare_ai_dataframe(self, data_points: List) -> pd.DataFrame:
        """Prepare standardized DataFrame from AI data points"""
        df = pd.DataFrame([
            {
                'date': point.timestamp,
                'model_name': getattr(point, 'model_name', f'Model {i}'),
                'accuracy': getattr(point, 'accuracy', 0),
                'parameters': getattr(point, 'parameters', 0),
                'year': point.timestamp.year,
                'source': getattr(point, 'source', 'Unknown')
            }
            for i, point in enumerate(data_points)
        ])
        
        df = df.sort_values('date').reset_index(drop=True)
        df['days_since_start'] = (df['date'] - df['date'].min()).dt.days
        df['years_since_start'] = df['days_since_start'] / 365.25
        
        return df
    
    def _analyze_time_periods(self, df: pd.DataFrame, 
                            time_periods: List[str] = None) -> Dict[str, Any]:
        """Analyze different time periods for trend comparison"""
        
        if time_periods is None:
            time_periods = ['all', 'recent_10_years', 'recent_5_years', 'recent_2_years']
        
        analysis = {}
        colors = self.COLOR_SCHEMES['climate']
        
        for period in time_periods:
            if period == 'all':
                period_df = df
                period_name = f"All Data ({df['date'].min().year}-{df['date'].max().year})"
            elif period == 'recent_10_years':
                cutoff_date = df['date'].max() - timedelta(days=365*10)
                period_df = df[df['date'] >= cutoff_date]
                period_name = "Last 10 Years"
            elif period == 'recent_5_years':
                cutoff_date = df['date'].max() - timedelta(days=365*5)
                period_df = df[df['date'] >= cutoff_date]
                period_name = "Last 5 Years"
            elif period == 'recent_2_years':
                cutoff_date = df['date'].max() - timedelta(days=365*2)
                period_df = df[df['date'] >= cutoff_date]
                period_name = "Last 2 Years"
            else:
                continue
            
            if len(period_df) < 2:
                continue
            
            # Calculate trend
            if 'value' in period_df.columns:
                x = period_df['days_since_start'].values
                y = period_df['value'].values
            elif 'accuracy' in period_df.columns:
                x = period_df['days_since_start'].values
                y = period_df['accuracy'].values
            else:
                continue
            
            # Linear regression
            slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
            
            # Calculate annual rate
            annual_rate = slope * 365.25
            
            # Statistical significance
            is_significant = p_value < 0.05
            
            analysis[period] = {
                'data': period_df,
                'name': period_name,
                'slope': slope,
                'intercept': intercept,
                'r_squared': r_value**2,
                'p_value': p_value,
                'annual_rate': annual_rate,
                'is_significant': is_significant,
                'std_err': std_err,
                'n_points': len(period_df)
            }
        
        return analysis
    
    def _create_enhanced_temperature_figure(self, df: pd.DataFrame, 
                                          predictions: List, 
                                          time_analysis: Dict) -> LivingFigure:
        """Create enhanced temperature figure with trend analysis"""
        
        colors = self.COLOR_SCHEMES['climate']
        
        # Create subplots with better spacing
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Global Surface Temperature Anomaly', 'Trend Analysis'),
            vertical_spacing=0.15,  # Increased spacing
            row_heights=[0.65, 0.35],  # Adjusted proportions
            specs=[[{"secondary_y": False}], [{"secondary_y": False}]]
        )
        
        # Main temperature plot
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=df['value'],
                mode='lines+markers',
                name='Observed Temperature',
                line=dict(color=colors['primary'], width=2),
                marker=dict(size=4, color=colors['primary']),
                hovertemplate='<b>%{fullData.name}</b><br>' +
                             'Date: %{x}<br>' +
                             'Temperature: %{y:.3f}°C<br>' +
                             '<extra></extra>'
            ),
            row=1, col=1
        )
        
        # Add trend lines for different periods
        for period, analysis in time_analysis.items():
            if analysis['is_significant']:
                period_df = analysis['data']
                x_trend = period_df['date']
                y_trend = analysis['slope'] * period_df['days_since_start'] + analysis['intercept']
                
                fig.add_trace(
                    go.Scatter(
                        x=x_trend,
                        y=y_trend,
                        mode='lines',
                        name=f"{analysis['name']} Trend",
                        line=dict(dash='dash', width=2),
                        hovertemplate=f"<b>{analysis['name']} Trend</b><br>" +
                                     f"Annual Rate: {analysis['annual_rate']:.4f}°C/year<br>" +
                                     f"R²: {analysis['r_squared']:.3f}<br>" +
                                     f"p-value: {analysis['p_value']:.3f}<br>" +
                                     '<extra></extra>'
                    ),
                    row=1, col=1
                )
        
        # Add predictions if available
        if predictions:
            for i, pred in enumerate(predictions):
                fig.add_trace(
                    go.Scatter(
                        x=[pred.get('start_date', df['date'].min()), 
                           pred.get('end_date', df['date'].max())],
                        y=[pred.get('value', 0), pred.get('value', 0)],
                        mode='lines',
                        name=f"Prediction {i+1}",
                        line=dict(color=colors['accent'], width=2, dash='dot')
                    ),
                    row=1, col=1
                )
        
        # Trend analysis subplot
        periods = list(time_analysis.keys())
        annual_rates = [time_analysis[p]['annual_rate'] for p in periods]
        period_names = [time_analysis[p]['name'] for p in periods]
        significance = [time_analysis[p]['is_significant'] for p in periods]
        
        colors_trend = [colors['tertiary'] if sig else colors['neutral'] for sig in significance]
        
        fig.add_trace(
            go.Bar(
                x=period_names,
                y=annual_rates,
                name='Annual Temperature Rate',
                marker_color=colors_trend,
                hovertemplate='<b>%{x}</b><br>' +
                             'Annual Rate: %{y:.4f}°C/year<br>' +
                             '<extra></extra>'
            ),
            row=2, col=1
        )
        
        # Update layout with better spacing
        fig.update_layout(
            title={
                'text': 'Global Surface Temperature Anomaly - Living Figure',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 18},
                'y': 0.95  # Position title higher
            },
            template=self.standard_template,
            height=900,  # Increased height for better spacing
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.15,  # Position legend below the figure
                xanchor="center",
                x=0.5,
                font=dict(size=10)
            ),
            margin=dict(t=80, b=80, l=60, r=60),  # Add margins for better spacing
            annotations=[
                dict(
                    x=0.02, y=0.02,
                    xref='paper', yref='paper',
                    text=f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')} UTC",
                    showarrow=False,
                    font=dict(size=9, color='gray')
                ),
                dict(
                    x=0.98, y=0.02,
                    xref='paper', yref='paper',
                    text=f"Data points: {len(df)}",
                    showarrow=False,
                    font=dict(size=9, color='gray')
                )
            ]
        )
        
        # Update axes
        fig.update_xaxes(title_text="Year", row=1, col=1)
        fig.update_yaxes(title_text="Temperature Anomaly (°C)", row=1, col=1)
        fig.update_xaxes(title_text="Time Period", row=2, col=1)
        fig.update_yaxes(title_text="Annual Rate (°C/year)", row=2, col=1)
        
        # Convert to HTML
        html_content = fig.to_html(include_plotlyjs='cdn', div_id="enhanced-temperature-figure")
        
        # Calculate metadata
        latest_value = df['value'].iloc[-1]
        latest_date = df['date'].iloc[-1]
        all_time_analysis = time_analysis.get('all', {})
        
        return LivingFigure(
            id="enhanced_temperature_evolution",
            title="Global Surface Temperature Anomaly - Enhanced",
            figure_type="multi_panel",
            data_source="NASA GISS",
            update_frequency="monthly",
            last_update=datetime.now(),
            html_content=html_content,
            metadata={
                "data_points": len(df),
                "latest_value": latest_value,
                "latest_date": latest_date.isoformat(),
                "time_span_years": (df['date'].max() - df['date'].min()).days / 365.25,
                "all_time_trend": all_time_analysis.get('annual_rate', 0),
                "all_time_r_squared": all_time_analysis.get('r_squared', 0),
                "all_time_significance": all_time_analysis.get('is_significant', False),
                "periods_analyzed": len(time_analysis)
            }
        )
    
    def _create_enhanced_co2_figure(self, df: pd.DataFrame, 
                                  predictions: List, 
                                  time_analysis: Dict) -> LivingFigure:
        """Create enhanced CO2 figure with trend analysis"""
        
        colors = self.COLOR_SCHEMES['climate']
        
        # Create subplots with better spacing
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Atmospheric CO₂ Concentration at Mauna Loa', 'Annual Growth Rate'),
            vertical_spacing=0.15,  # Increased spacing
            row_heights=[0.65, 0.35],  # Adjusted proportions
            specs=[[{"secondary_y": False}], [{"secondary_y": False}]]
        )
        
        # Main CO2 plot
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=df['value'],
                mode='lines+markers',
                name='CO₂ Concentration',
                line=dict(color=colors['primary'], width=2),
                marker=dict(size=4, color=colors['primary']),
                hovertemplate='<b>%{fullData.name}</b><br>' +
                             'Date: %{x}<br>' +
                             'CO₂: %{y:.2f} ppm<br>' +
                             '<extra></extra>'
            ),
            row=1, col=1
        )
        
        # Add trend lines for different periods
        for period, analysis in time_analysis.items():
            if analysis['is_significant']:
                period_df = analysis['data']
                x_trend = period_df['date']
                y_trend = analysis['slope'] * period_df['days_since_start'] + analysis['intercept']
                
                fig.add_trace(
                    go.Scatter(
                        x=x_trend,
                        y=y_trend,
                        mode='lines',
                        name=f"{analysis['name']} Trend",
                        line=dict(dash='dash', width=2),
                        hovertemplate=f"<b>{analysis['name']} Trend</b><br>" +
                                     f"Annual Rate: {analysis['annual_rate']:.2f} ppm/year<br>" +
                                     f"R²: {analysis['r_squared']:.3f}<br>" +
                                     '<extra></extra>'
                    ),
                    row=1, col=1
                )
        
        # Add predictions if available
        if predictions:
            for i, pred in enumerate(predictions):
                fig.add_trace(
                    go.Scatter(
                        x=[pred.get('start_date', df['date'].min()), 
                           pred.get('end_date', df['date'].max())],
                        y=[pred.get('value', 0), pred.get('value', 0)],
                        mode='lines',
                        name=f"Prediction {i+1}",
                        line=dict(color=colors['accent'], width=2, dash='dot')
                    ),
                    row=1, col=1
                )
        
        # Annual growth rate subplot
        periods = list(time_analysis.keys())
        annual_rates = [time_analysis[p]['annual_rate'] for p in periods]
        period_names = [time_analysis[p]['name'] for p in periods]
        significance = [time_analysis[p]['is_significant'] for p in periods]
        
        colors_trend = [colors['tertiary'] if sig else colors['neutral'] for sig in significance]
        
        fig.add_trace(
            go.Bar(
                x=period_names,
                y=annual_rates,
                name='Annual CO₂ Growth Rate',
                marker_color=colors_trend,
                hovertemplate='<b>%{x}</b><br>' +
                             'Annual Rate: %{y:.2f} ppm/year<br>' +
                             '<extra></extra>'
            ),
            row=2, col=1
        )
        
        # Update layout with better spacing
        fig.update_layout(
            title={
                'text': 'Atmospheric CO₂ Concentration - Living Figure',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 18},
                'y': 0.95  # Position title higher
            },
            template=self.standard_template,
            height=900,  # Increased height for better spacing
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.15,  # Position legend below the figure
                xanchor="center",
                x=0.5,
                font=dict(size=10)
            ),
            margin=dict(t=80, b=80, l=60, r=60),  # Add margins for better spacing
            annotations=[
                dict(
                    x=0.02, y=0.02,
                    xref='paper', yref='paper',
                    text=f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')} UTC",
                    showarrow=False,
                    font=dict(size=9, color='gray')
                ),
                dict(
                    x=0.98, y=0.02,
                    xref='paper', yref='paper',
                    text=f"Data points: {len(df)}",
                    showarrow=False,
                    font=dict(size=9, color='gray')
                )
            ]
        )
        
        # Update axes
        fig.update_xaxes(title_text="Year", row=1, col=1)
        fig.update_yaxes(title_text="CO₂ Concentration (ppm)", row=1, col=1)
        fig.update_xaxes(title_text="Time Period", row=2, col=1)
        fig.update_yaxes(title_text="Annual Growth Rate (ppm/year)", row=2, col=1)
        
        # Convert to HTML
        html_content = fig.to_html(include_plotlyjs='cdn', div_id="enhanced-co2-figure")
        
        # Calculate metadata
        latest_value = df['value'].iloc[-1]
        latest_date = df['date'].iloc[-1]
        all_time_analysis = time_analysis.get('all', {})
        
        return LivingFigure(
            id="enhanced_co2_evolution",
            title="Atmospheric CO₂ Concentration - Enhanced",
            figure_type="multi_panel",
            data_source="NOAA Mauna Loa",
            update_frequency="weekly",
            last_update=datetime.now(),
            html_content=html_content,
            metadata={
                "data_points": len(df),
                "latest_value": latest_value,
                "latest_date": latest_date.isoformat(),
                "time_span_years": (df['date'].max() - df['date'].min()).days / 365.25,
                "all_time_trend": all_time_analysis.get('annual_rate', 0),
                "all_time_r_squared": all_time_analysis.get('r_squared', 0),
                "all_time_significance": all_time_analysis.get('is_significant', False),
                "periods_analyzed": len(time_analysis)
            }
        )
    
    def _create_enhanced_imagenet_figure(self, df: pd.DataFrame, 
                                       predictions: List, 
                                       time_analysis: Dict) -> LivingFigure:
        """Create enhanced ImageNet accuracy figure with trend analysis"""
        
        colors = self.COLOR_SCHEMES['ai']
        
        # Create subplots with better spacing
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('ImageNet Classification Accuracy Evolution', 'Model Parameters Over Time'),
            vertical_spacing=0.15,  # Increased spacing
            row_heights=[0.6, 0.4],  # Keep proportions for AI data
            specs=[[{"secondary_y": False}], [{"secondary_y": False}]]
        )
        
        # Main accuracy plot
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=df['accuracy'],
                mode='lines+markers',
                name='ImageNet Accuracy',
                line=dict(color=colors['primary'], width=3),
                marker=dict(size=8, color=colors['primary']),
                text=df['model_name'],
                hovertemplate='<b>%{text}</b><br>' +
                             'Date: %{x}<br>' +
                             'Accuracy: %{y:.2f}%<br>' +
                             '<extra></extra>'
            ),
            row=1, col=1
        )
        
        # Add human performance line
        fig.add_hline(
            y=95.0, 
            line_dash="dash", 
            line_color=colors['accent'],
            annotation_text="Human Performance (~95%)",
            row=1, col=1
        )
        
        # Add trend line
        all_analysis = time_analysis.get('all', {})
        if all_analysis.get('is_significant'):
            x_trend = df['date']
            y_trend = all_analysis['slope'] * df['days_since_start'] + all_analysis['intercept']
            
            fig.add_trace(
                go.Scatter(
                    x=x_trend,
                    y=y_trend,
                    mode='lines',
                    name='Overall Trend',
                    line=dict(dash='dash', width=2, color=colors['secondary']),
                    hovertemplate=f"<b>Overall Trend</b><br>" +
                                 f"Annual Rate: {all_analysis['annual_rate']:.2f}%/year<br>" +
                                 f"R²: {all_analysis['r_squared']:.3f}<br>" +
                                 '<extra></extra>'
                ),
                row=1, col=1
            )
        
        # Model parameters plot
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=df['parameters'],
                mode='lines+markers',
                name='Model Parameters',
                line=dict(color=colors['tertiary'], width=2),
                marker=dict(size=6, color=colors['tertiary']),
                text=df['model_name'],
                hovertemplate='<b>%{text}</b><br>' +
                             'Date: %{x}<br>' +
                             'Parameters: %{y:,}<br>' +
                             '<extra></extra>',
                yaxis='y2'
            ),
            row=2, col=1
        )
        
        # Update layout with better spacing
        fig.update_layout(
            title={
                'text': 'ImageNet Classification Accuracy Evolution - Living Figure',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 18},
                'y': 0.95  # Position title higher
            },
            template=self.standard_template,
            height=900,  # Increased height for better spacing
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.15,  # Position legend below the figure
                xanchor="center",
                x=0.5,
                font=dict(size=10)
            ),
            margin=dict(t=80, b=80, l=60, r=60),  # Add margins for better spacing
            annotations=[
                dict(
                    x=0.02, y=0.02,
                    xref='paper', yref='paper',
                    text=f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')} UTC",
                    showarrow=False,
                    font=dict(size=9, color='gray')
                ),
                dict(
                    x=0.98, y=0.02,
                    xref='paper', yref='paper',
                    text=f"Models: {len(df)}",
                    showarrow=False,
                    font=dict(size=9, color='gray')
                )
            ]
        )
        
        # Update axes
        fig.update_xaxes(title_text="Year", row=1, col=1)
        fig.update_yaxes(title_text="Top-5 Accuracy (%)", row=1, col=1)
        fig.update_xaxes(title_text="Year", row=2, col=1)
        fig.update_yaxes(title_text="Model Parameters", row=2, col=1, type="log")
        
        # Convert to HTML
        html_content = fig.to_html(include_plotlyjs='cdn', div_id="enhanced-imagenet-figure")
        
        # Calculate metadata
        latest_accuracy = df['accuracy'].iloc[-1]
        latest_model = df['model_name'].iloc[-1]
        latest_date = df['date'].iloc[-1]
        
        return LivingFigure(
            id="enhanced_imagenet_evolution",
            title="ImageNet Classification Accuracy Evolution - Enhanced",
            figure_type="multi_panel",
            data_source="Papers With Code",
            update_frequency="daily",
            last_update=datetime.now(),
            html_content=html_content,
            metadata={
                "data_points": len(df),
                "latest_accuracy": latest_accuracy,
                "latest_model": latest_model,
                "latest_date": latest_date.isoformat(),
                "time_span_years": (df['date'].max() - df['date'].min()).days / 365.25,
                "accuracy_improvement": latest_accuracy - df['accuracy'].iloc[0],
                "parameter_growth": df['parameters'].iloc[-1] / df['parameters'].iloc[0] if df['parameters'].iloc[0] > 0 else 0,
                "all_time_trend": all_analysis.get('annual_rate', 0),
                "all_time_r_squared": all_analysis.get('r_squared', 0)
            }
        )
    
    def _create_enhanced_citation_figure(self, df: pd.DataFrame, 
                                       predictions: List, 
                                       time_analysis: Dict) -> LivingFigure:
        """Create enhanced citation network figure"""
        # Implementation for citation network visualization
        # This would be more complex with network graphs
        pass
    
    def _create_enhanced_architecture_figure(self, df: pd.DataFrame, 
                                           predictions: List, 
                                           time_analysis: Dict) -> LivingFigure:
        """Create enhanced architecture evolution figure"""
        # Implementation for architecture evolution visualization
        pass
    
    def _create_enhanced_sea_level_figure(self, df: pd.DataFrame, 
                                        predictions: List, 
                                        time_analysis: Dict) -> LivingFigure:
        """Create enhanced sea level figure"""
        # Implementation for sea level visualization
        pass
