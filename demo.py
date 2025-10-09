#!/usr/bin/env python3
"""
Demo script for Intelligent Paper Pipeline

This script demonstrates the basic functionality of the system
without requiring a full Streamlit setup.
"""

import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.data_sources import DataSourceRegistry
from src.living_figures import LivingFigureGenerator
from src.utils.data_parsers import parse_noaa_co2, parse_giss_temperature

def demo_data_sources():
    """Demo the data sources functionality"""
    print("🔍 Testing Data Sources...")
    
    # Initialize data source registry
    registry = DataSourceRegistry()
    
    # Get status of all sources
    status = registry.get_data_status()
    
    print(f"📊 Found {len(status)} data sources:")
    for name, info in status.items():
        print(f"  - {name}: {info['status']} (last update: {info['last_update']})")
    
    return registry

def demo_living_figures():
    """Demo the living figures functionality"""
    print("\n📈 Testing Living Figures...")
    
    # Initialize figure generator
    generator = LivingFigureGenerator()
    
    # Create some sample data
    from src.data_sources import ClimateDataPoint
    
    sample_data = [
        ClimateDataPoint(
            timestamp=datetime(2020, 1, 1),
            value=414.0,
            unit="ppm",
            source="NOAA Mauna Loa"
        ),
        ClimateDataPoint(
            timestamp=datetime(2021, 1, 1),
            value=416.0,
            unit="ppm",
            source="NOAA Mauna Loa"
        ),
        ClimateDataPoint(
            timestamp=datetime(2022, 1, 1),
            value=418.0,
            unit="ppm",
            source="NOAA Mauna Loa"
        )
    ]
    
    # Create a CO2 figure
    try:
        figure = generator.create_climate_figure("co2", sample_data)
        print(f"✅ Created living figure: {figure.title}")
        print(f"   - Type: {figure.figure_type}")
        print(f"   - Data source: {figure.data_source}")
        print(f"   - Update frequency: {figure.update_frequency}")
        print(f"   - Data points: {figure.metadata['data_points']}")
        
        # Save figure HTML
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        
        output_file = output_dir / f"demo_figure_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(output_file, 'w') as f:
            f.write(figure.html_content)
        
        print(f"   - Saved to: {output_file}")
        
    except Exception as e:
        print(f"❌ Error creating figure: {e}")

def demo_data_parsers():
    """Demo the data parsers functionality"""
    print("\n🔧 Testing Data Parsers...")
    
    # Sample NOAA CO2 data
    sample_co2_data = """# CO2 data from Mauna Loa Observatory
# Date, CO2 (ppm)
2020,1,1,2020.001,414.0
2021,1,1,2021.001,416.0
2022,1,1,2022.001,418.0
"""
    
    try:
        co2_points = parse_noaa_co2(sample_co2_data)
        print(f"✅ Parsed {len(co2_points)} CO2 data points")
        for point in co2_points:
            print(f"   - {point['timestamp'].strftime('%Y-%m-%d')}: {point['value']} {point['unit']}")
    except Exception as e:
        print(f"❌ Error parsing CO2 data: {e}")

def main():
    """Main demo function"""
    print("🚀 Intelligent Paper Pipeline Demo")
    print("=" * 50)
    
    try:
        # Test data sources
        registry = demo_data_sources()
        
        # Test data parsers
        demo_data_parsers()
        
        # Test living figures
        demo_living_figures()
        
        print("\n✅ Demo completed successfully!")
        print("\n📝 Next steps:")
        print("   1. Run 'streamlit run app.py' to start the web interface")
        print("   2. Upload a PDF to test the full pipeline")
        print("   3. Check the 'output/' directory for generated figures")
        
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
