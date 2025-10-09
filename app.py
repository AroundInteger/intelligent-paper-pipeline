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
    from src.enhanced_figures import EnhancedFigureGenerator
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
    
    # Initialize data sources and figure generators
    data_sources = DataSourceRegistry()
    figure_generator = LivingFigureGenerator()
    enhanced_generator = EnhancedFigureGenerator()
    
    # Climate Figures
    if enable_climate:
        st.subheader("🌡️ Climate Science Figures")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🌡️ Global Temperature", use_container_width=True):
                with st.spinner("Loading temperature data..."):
                    try:
                        # Update data sources
                        data_sources.update_all_sources()
                        climate_data = data_sources.get_climate_data()
                        
                        if 'temperature_nasa' in climate_data and climate_data['temperature_nasa']:
                            # Create enhanced temperature figure with time series analysis
                            temp_figure = enhanced_generator.create_standardized_climate_figure(
                                "temperature", 
                                climate_data['temperature_nasa'],
                                time_periods=['all', 'recent_10_years', 'recent_5_years', 'recent_2_years']
                            )
                            
                            st.success(f"✅ Loaded {len(climate_data['temperature_nasa'])} temperature data points")
                            
                            # Display enhanced figure
                            st.subheader("🌡️ Global Surface Temperature Anomaly - Enhanced Analysis")
                            st.components.v1.html(temp_figure.html_content, height=900)
                            
                            # Show enhanced data info
                            latest = climate_data['temperature_nasa'][-1]
                            metadata = temp_figure.metadata
                            
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Latest Value", f"{latest.value:.3f}°C", 
                                         f"{latest.timestamp.strftime('%Y-%m-%d')}")
                            with col2:
                                st.metric("All-Time Trend", f"{metadata['all_time_trend']:.4f}°C/year",
                                         "Significant" if metadata['all_time_significance'] else "Not Significant")
                            with col3:
                                st.metric("Time Span", f"{metadata['time_span_years']:.1f} years",
                                         f"{metadata['data_points']} data points")
                        else:
                            st.error("❌ No temperature data available")
                    except Exception as e:
                        st.error(f"❌ Error loading temperature data: {e}")
        
        with col2:
            if st.button("🌍 CO₂ Concentration", use_container_width=True):
                with st.spinner("Loading CO₂ data..."):
                    try:
                        # Update data sources
                        data_sources.update_all_sources()
                        climate_data = data_sources.get_climate_data()
                        
                        if 'co2_noaa' in climate_data and climate_data['co2_noaa']:
                            # Create enhanced CO2 figure with time series analysis
                            co2_figure = enhanced_generator.create_standardized_climate_figure(
                                "co2", 
                                climate_data['co2_noaa'],
                                time_periods=['all', 'recent_10_years', 'recent_5_years', 'recent_2_years']
                            )
                            
                            st.success(f"✅ Loaded {len(climate_data['co2_noaa'])} CO₂ data points")
                            
                            # Display enhanced figure
                            st.subheader("🌍 Atmospheric CO₂ Concentration - Enhanced Analysis")
                            st.components.v1.html(co2_figure.html_content, height=900)
                            
                            # Show enhanced data info
                            latest = climate_data['co2_noaa'][-1]
                            metadata = co2_figure.metadata
                            
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Latest Value", f"{latest.value:.2f} {latest.unit}", 
                                         f"{latest.timestamp.strftime('%Y-%m-%d')}")
                            with col2:
                                st.metric("All-Time Trend", f"{metadata['all_time_trend']:.2f} ppm/year",
                                         "Significant" if metadata['all_time_significance'] else "Not Significant")
                            with col3:
                                st.metric("Time Span", f"{metadata['time_span_years']:.1f} years",
                                         f"{metadata['data_points']} data points")
                        else:
                            st.error("❌ No CO₂ data available")
                    except Exception as e:
                        st.error(f"❌ Error loading CO₂ data: {e}")
        
        with col3:
            if st.button("🌊 Sea Level Rise", use_container_width=True):
                st.info("🌊 Sea level data source not yet implemented")
                st.info("This will be added in the next update")
    
    # AI Figures
    if enable_ai:
        st.subheader("🤖 AI Research Figures")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📈 ImageNet Accuracy", use_container_width=True):
                with st.spinner("Loading ImageNet data..."):
                    try:
                        # Update data sources
                        data_sources.update_all_sources()
                        ai_data = data_sources.get_ai_data()
                        
                        if 'imagenet_pwc' in ai_data and ai_data['imagenet_pwc']:
                            # Create enhanced ImageNet figure with time series analysis
                            imagenet_figure = enhanced_generator.create_standardized_ai_figure(
                                "imagenet_accuracy", 
                                ai_data['imagenet_pwc'],
                                time_periods=['all', 'recent_10_years', 'recent_5_years']
                            )
                            
                            st.success(f"✅ Loaded {len(ai_data['imagenet_pwc'])} ImageNet data points")
                            
                            # Display enhanced figure
                            st.subheader("📈 ImageNet Classification Accuracy Evolution - Enhanced Analysis")
                            st.components.v1.html(imagenet_figure.html_content, height=900)
                            
                            # Show enhanced data info
                            latest = ai_data['imagenet_pwc'][-1]
                            metadata = imagenet_figure.metadata
                            
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Latest Model", f"{latest.model_name}", 
                                         f"{latest.accuracy}% accuracy")
                            with col2:
                                st.metric("Accuracy Improvement", f"{metadata['accuracy_improvement']:.1f}%",
                                         f"Over {metadata['time_span_years']:.1f} years")
                            with col3:
                                st.metric("Parameter Growth", f"{metadata['parameter_growth']:.1f}x",
                                         f"From {ai_data['imagenet_pwc'][0].parameters:,} to {latest.parameters:,}")
                        else:
                            st.error("❌ No ImageNet data available")
                    except Exception as e:
                        st.error(f"❌ Error loading ImageNet data: {e}")
        
        with col2:
            if st.button("🏗️ Architecture Evolution", use_container_width=True):
                with st.spinner("Loading architecture data..."):
                    try:
                        # Update data sources
                        data_sources.update_all_sources()
                        ai_data = data_sources.get_ai_data()
                        
                        if 'imagenet_pwc' in ai_data and ai_data['imagenet_pwc']:
                            # Create architecture figure
                            arch_figure = figure_generator.create_ai_figure("architecture_evolution", ai_data['imagenet_pwc'])
                            
                            st.success(f"✅ Loaded {len(ai_data['imagenet_pwc'])} architecture data points")
                            
                            # Display the figure
                            st.subheader("🏗️ Neural Architecture Evolution")
                            st.components.v1.html(arch_figure.html_content, height=500)
                            
                            # Show data info
                            latest = ai_data['imagenet_pwc'][-1]
                            st.info(f"📊 Latest: {latest.model_name} ({latest.parameters:,} parameters)")
                        else:
                            st.error("❌ No architecture data available")
                    except Exception as e:
                        st.error(f"❌ Error loading architecture data: {e}")
        
        with col3:
            if st.button("📚 Citation Network", use_container_width=True):
                with st.spinner("Loading citation data..."):
                    try:
                        # Update data sources
                        data_sources.update_all_sources()
                        ai_data = data_sources.get_ai_data()
                        
                        if 'semantic_scholar' in ai_data and ai_data['semantic_scholar']:
                            # Create citation figure
                            citation_figure = figure_generator.create_ai_figure("citation_network", ai_data['semantic_scholar'])
                            
                            st.success(f"✅ Loaded {len(ai_data['semantic_scholar'])} citation data points")
                            
                            # Display the figure
                            st.subheader("📚 Citation Network Growth")
                            st.components.v1.html(citation_figure.html_content, height=500)
                        else:
                            st.error("❌ No citation data available")
                    except Exception as e:
                        st.error(f"❌ Error loading citation data: {e}")
    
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
