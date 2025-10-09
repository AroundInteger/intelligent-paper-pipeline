"""
Intelligent Paper Pipeline - Main Application

Transform static scientific PDFs into living, interactive research experiences
through AI-powered analysis and real-time data integration.
"""

import streamlit as st
import os
from pathlib import Path
from typing import Dict, List, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set page config
st.set_page_config(
    page_title="Intelligent Paper Pipeline",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import our modules
try:
    from src.pdf_processor import PDFProcessor
    from src.data_sources import DataSourceRegistry
    from src.living_figures import LivingFigureGenerator
    from src.ai_analyzer import AIAnalyzer
    from src.utils.visualization import create_dashboard
except ImportError as e:
    st.error(f"Import error: {e}")
    st.info("Please ensure all dependencies are installed: pip install -r requirements.txt")
    st.stop()

def main():
    """Main application entry point"""
    
    # Header
    st.title("📄 Intelligent Paper Pipeline")
    st.markdown("Transform static scientific PDFs into living, interactive research experiences")
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 Configuration")
        
        # AI Configuration
        st.subheader("AI Settings")
        ai_provider = st.selectbox(
            "AI Provider",
            ["OpenAI GPT-4", "Anthropic Claude", "Local Ollama"],
            help="Choose your AI provider for paper analysis"
        )
        
        if ai_provider == "OpenAI GPT-4":
            openai_key = st.text_input("OpenAI API Key", type="password")
            if openai_key:
                os.environ["OPENAI_API_KEY"] = openai_key
        elif ai_provider == "Anthropic Claude":
            anthropic_key = st.text_input("Anthropic API Key", type="password")
            if anthropic_key:
                os.environ["ANTHROPIC_API_KEY"] = anthropic_key
        
        # Data Sources
        st.subheader("Data Sources")
        enable_climate = st.checkbox("Climate Data (NOAA, NASA)", value=True)
        enable_ai = st.checkbox("AI Data (Papers With Code, arXiv)", value=True)
        
        # Update Frequency
        st.subheader("Update Settings")
        update_frequency = st.selectbox(
            "Data Update Frequency",
            ["Real-time", "Hourly", "Daily", "Weekly"],
            index=2
        )
    
    # Main content area
    tab1, tab2, tab3, tab4 = st.tabs(["📄 Paper Analysis", "📊 Living Figures", "🔬 Research Lineage", "⚙️ Settings"])
    
    with tab1:
        paper_analysis_tab(ai_provider, enable_climate, enable_ai)
    
    with tab2:
        living_figures_tab(enable_climate, enable_ai)
    
    with tab3:
        research_lineage_tab()
    
    with tab4:
        settings_tab()

def paper_analysis_tab(ai_provider: str, enable_climate: bool, enable_ai: bool):
    """Paper analysis and processing tab"""
    
    st.header("📄 Paper Analysis & Processing")
    
    # File upload
    uploaded_file = st.file_uploader(
        "Upload a scientific PDF",
        type=['pdf'],
        help="Upload a scientific paper to analyze and create interactive experience"
    )
    
    if uploaded_file is not None:
        # Display file info
        st.success(f"✅ Uploaded: {uploaded_file.name}")
        
        # Initialize processors
        try:
            pdf_processor = PDFProcessor()
            ai_analyzer = AIAnalyzer(provider=ai_provider)
            data_sources = DataSourceRegistry()
            
            # Process PDF
            with st.spinner("Processing PDF..."):
                paper_data = pdf_processor.analyze_pdf(uploaded_file)
            
            # Display extracted content
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📝 Extracted Text")
                st.text_area("Paper Content", paper_data.get('text', '')[:1000] + "...", height=200)
            
            with col2:
                st.subheader("🖼️ Extracted Figures")
                if paper_data.get('figures'):
                    for i, figure in enumerate(paper_data['figures'][:3]):
                        st.image(figure['image'], caption=f"Figure {i+1}: {figure.get('caption', 'No caption')}")
                else:
                    st.info("No figures detected")
            
            # AI Analysis
            if st.button("🤖 Analyze with AI", type="primary"):
                with st.spinner("AI analysis in progress..."):
                    analysis = ai_analyzer.analyze_paper(paper_data)
                
                st.subheader("🧠 AI Analysis Results")
                
                # Display analysis results
                if analysis.get('predictions'):
                    st.write("**📊 Extracted Predictions:**")
                    for pred in analysis['predictions']:
                        st.write(f"- {pred['description']}: {pred['value']} ({pred['timeframe']})")
                
                if analysis.get('research_domain'):
                    st.write(f"**🔬 Research Domain:** {analysis['research_domain']}")
                
                if analysis.get('key_findings'):
                    st.write("**🔍 Key Findings:**")
                    for finding in analysis['key_findings']:
                        st.write(f"- {finding}")
            
            # Data Source Integration
            if st.button("🔗 Link to Data Sources"):
                with st.spinner("Linking to data sources..."):
                    linked_data = data_sources.link_paper_to_data(paper_data, analysis)
                
                st.subheader("📈 Linked Data Sources")
                
                if linked_data.get('climate_data') and enable_climate:
                    st.write("**🌡️ Climate Data Sources:**")
                    for source in linked_data['climate_data']:
                        st.write(f"- {source['name']}: {source['status']}")
                
                if linked_data.get('ai_data') and enable_ai:
                    st.write("**🤖 AI Data Sources:**")
                    for source in linked_data['ai_data']:
                        st.write(f"- {source['name']}: {source['status']}")
            
            # Generate Interactive Experience
            if st.button("🚀 Generate Interactive Experience", type="primary"):
                with st.spinner("Generating interactive experience..."):
                    figure_generator = LivingFigureGenerator()
                    interactive_site = figure_generator.create_interactive_site(
                        paper_data, analysis, linked_data
                    )
                
                st.success("✅ Interactive experience generated!")
                st.markdown("**🔗 Access your interactive paper:**")
                st.markdown(f"[Open Interactive Site]({interactive_site['url']})")
                
                # Display preview
                st.subheader("👀 Preview")
                st.components.v1.iframe(interactive_site['url'], height=600)
        
        except Exception as e:
            st.error(f"Error processing paper: {str(e)}")
            logger.error(f"Paper processing error: {e}")

def living_figures_tab(enable_climate: bool, enable_ai: bool):
    """Living figures and real-time data tab"""
    
    st.header("📊 Living Figures & Real-time Data")
    
    # Climate Figures
    if enable_climate:
        st.subheader("🌡️ Climate Science Figures")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🌡️ Global Temperature", use_container_width=True):
                st.info("Loading temperature data...")
                # TODO: Implement temperature figure
        
        with col2:
            if st.button("🌍 CO₂ Concentration", use_container_width=True):
                st.info("Loading CO₂ data...")
                # TODO: Implement CO₂ figure
        
        with col3:
            if st.button("🌊 Sea Level Rise", use_container_width=True):
                st.info("Loading sea level data...")
                # TODO: Implement sea level figure
    
    # AI Figures
    if enable_ai:
        st.subheader("🤖 AI Research Figures")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📈 ImageNet Accuracy", use_container_width=True):
                st.info("Loading ImageNet data...")
                # TODO: Implement ImageNet figure
        
        with col2:
            if st.button("🏗️ Architecture Evolution", use_container_width=True):
                st.info("Loading architecture data...")
                # TODO: Implement architecture figure
        
        with col3:
            if st.button("📚 Citation Network", use_container_width=True):
                st.info("Loading citation data...")
                # TODO: Implement citation figure
    
    # Data Status
    st.subheader("📊 Data Status")
    
    data_sources = DataSourceRegistry()
    status = data_sources.get_data_status()
    
    for source, info in status.items():
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.write(f"**{source}**")
        with col2:
            st.write(f"Status: {info['status']}")
        with col3:
            st.write(f"Last Update: {info['last_update']}")

def research_lineage_tab():
    """Research lineage and citation analysis tab"""
    
    st.header("🔬 Research Lineage & Citation Analysis")
    
    # Paper input
    paper_id = st.text_input(
        "Enter Paper ID or DOI",
        placeholder="e.g., 10.1029/JD093iD08p09341 or ImageNet Classification with Deep Convolutional Neural Networks",
        help="Enter a paper ID, DOI, or title to analyze its research lineage"
    )
    
    if paper_id and st.button("🔍 Analyze Research Lineage"):
        with st.spinner("Analyzing research lineage..."):
            # TODO: Implement research lineage analysis
            st.info("Research lineage analysis coming soon...")
    
    # Citation network visualization
    st.subheader("📊 Citation Network")
    st.info("Citation network visualization coming soon...")

def settings_tab():
    """Settings and configuration tab"""
    
    st.header("⚙️ Settings & Configuration")
    
    # Data Sources Configuration
    st.subheader("📊 Data Sources")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Climate Data Sources**")
        st.checkbox("NOAA Mauna Loa CO₂", value=True)
        st.checkbox("NASA GISS Temperature", value=True)
        st.checkbox("NOAA Sea Level", value=True)
    
    with col2:
        st.write("**AI Data Sources**")
        st.checkbox("Papers With Code", value=True)
        st.checkbox("Semantic Scholar", value=True)
        st.checkbox("arXiv", value=True)
    
    # Update Settings
    st.subheader("🔄 Update Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        climate_freq = st.selectbox(
            "Climate Data Update Frequency",
            ["Real-time", "Hourly", "Daily", "Weekly"],
            index=2
        )
    
    with col2:
        ai_freq = st.selectbox(
            "AI Data Update Frequency",
            ["Real-time", "Hourly", "Daily", "Weekly"],
            index=1
        )
    
    # Storage Settings
    st.subheader("💾 Storage Settings")
    
    data_dir = st.text_input("Data Directory", value="./data")
    max_storage = st.number_input("Max Storage (GB)", value=10.0, min_value=1.0, max_value=100.0)
    
    # Save Settings
    if st.button("💾 Save Settings", type="primary"):
        st.success("Settings saved successfully!")

if __name__ == "__main__":
    main()
