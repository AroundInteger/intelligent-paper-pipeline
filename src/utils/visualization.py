"""
Visualization Module

Helper functions for creating visualizations and dashboards
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List, Any, Optional
import pandas as pd
from datetime import datetime

def create_dashboard(data: Dict[str, Any]) -> None:
    """Create a Streamlit dashboard from data"""
    
    st.title("📊 Intelligent Paper Dashboard")
    
    # Data overview
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Papers Analyzed", data.get('papers_count', 0))
    
    with col2:
        st.metric("Data Sources", data.get('data_sources_count', 0))
    
    with col3:
        st.metric("Living Figures", data.get('living_figures_count', 0))
    
    with col4:
        st.metric("Last Update", data.get('last_update', 'Never'))
    
    # Charts section
    st.subheader("📈 Data Trends")
    
    if 'climate_data' in data:
        create_climate_charts(data['climate_data'])
    
    if 'ai_data' in data:
        create_ai_charts(data['ai_data'])

def create_climate_charts(climate_data: Dict[str, Any]) -> None:
    """Create climate-related charts"""
    
    st.subheader("🌡️ Climate Data")
    
    # Temperature chart
    if 'temperature' in climate_data:
        temp_df = pd.DataFrame(climate_data['temperature'])
        
        fig = px.line(
            temp_df, 
            x='timestamp', 
            y='value',
            title='Global Temperature Anomaly',
            labels={'value': 'Temperature Anomaly (°C)', 'timestamp': 'Date'}
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # CO2 chart
    if 'co2' in climate_data:
        co2_df = pd.DataFrame(climate_data['co2'])
        
        fig = px.line(
            co2_df,
            x='timestamp',
            y='value',
            title='Atmospheric CO₂ Concentration',
            labels={'value': 'CO₂ (ppm)', 'timestamp': 'Date'}
        )
        
        st.plotly_chart(fig, use_container_width=True)

def create_ai_charts(ai_data: Dict[str, Any]) -> None:
    """Create AI-related charts"""
    
    st.subheader("🤖 AI Research Data")
    
    # ImageNet accuracy chart
    if 'imagenet' in ai_data:
        imagenet_df = pd.DataFrame(ai_data['imagenet'])
        
        fig = px.line(
            imagenet_df,
            x='timestamp',
            y='accuracy',
            title='ImageNet Classification Accuracy Evolution',
            labels={'accuracy': 'Top-5 Accuracy (%)', 'timestamp': 'Date'}
        )
        
        st.plotly_chart(fig, use_container_width=True)

def create_status_indicator(status: str) -> str:
    """Create a status indicator emoji"""
    status_map = {
        'active': '🟢',
        'error': '🔴',
        'warning': '🟡',
        'unknown': '⚪'
    }
    return status_map.get(status, '⚪')

def format_number(num: float) -> str:
    """Format large numbers for display"""
    if num >= 1_000_000:
        return f"{num/1_000_000:.1f}M"
    elif num >= 1_000:
        return f"{num/1_000:.1f}K"
    else:
        return str(num)

def create_metric_card(title: str, value: Any, delta: Optional[str] = None) -> None:
    """Create a metric card in Streamlit"""
    st.metric(
        label=title,
        value=value,
        delta=delta
    )

def create_info_box(message: str, type: str = "info") -> None:
    """Create an info box in Streamlit"""
    if type == "success":
        st.success(message)
    elif type == "warning":
        st.warning(message)
    elif type == "error":
        st.error(message)
    else:
        st.info(message)

def create_progress_bar(current: int, total: int, label: str = "Progress") -> None:
    """Create a progress bar in Streamlit"""
    progress = current / total if total > 0 else 0
    st.progress(progress)
    st.caption(f"{label}: {current}/{total} ({progress:.1%})")

def create_data_table(data: List[Dict[str, Any]], title: str = "Data Table") -> None:
    """Create a data table in Streamlit"""
    if data:
        df = pd.DataFrame(data)
        st.subheader(title)
        st.dataframe(df, use_container_width=True)
    else:
        st.info(f"No data available for {title}")

def create_timeline_chart(data: List[Dict[str, Any]], x_col: str, y_col: str, title: str) -> None:
    """Create a timeline chart"""
    if data:
        df = pd.DataFrame(data)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df[x_col],
            y=df[y_col],
            mode='lines+markers',
            name=title
        ))
        
        fig.update_layout(
            title=title,
            xaxis_title=x_col,
            yaxis_title=y_col,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info(f"No data available for {title}")

def create_comparison_chart(data1: List[Dict], data2: List[Dict], 
                          x_col: str, y_col: str, title: str,
                          label1: str = "Dataset 1", label2: str = "Dataset 2") -> None:
    """Create a comparison chart between two datasets"""
    
    fig = go.Figure()
    
    if data1:
        df1 = pd.DataFrame(data1)
        fig.add_trace(go.Scatter(
            x=df1[x_col],
            y=df1[y_col],
            mode='lines+markers',
            name=label1,
            line=dict(color='blue')
        ))
    
    if data2:
        df2 = pd.DataFrame(data2)
        fig.add_trace(go.Scatter(
            x=df2[x_col],
            y=df2[y_col],
            mode='lines+markers',
            name=label2,
            line=dict(color='red')
        ))
    
    fig.update_layout(
        title=title,
        xaxis_title=x_col,
        yaxis_title=y_col,
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)
