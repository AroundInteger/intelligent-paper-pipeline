#!/usr/bin/env python3
"""
Comprehensive test script for Climate and AI data pipelines

This script tests all data sources and living figure generation
before testing with real PDFs.
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.data_sources import DataSourceRegistry, ClimateDataPoint, AIDataPoint
from src.living_figures import LivingFigureGenerator
from src.utils.data_parsers import parse_noaa_co2, parse_giss_temperature

def test_climate_data_pipeline():
    """Test the complete climate data pipeline"""
    print("🌡️ Testing Climate Data Pipeline")
    print("=" * 50)
    
    # Initialize data source registry
    registry = DataSourceRegistry()
    
    # Test NOAA CO2 data source
    print("\n1. Testing NOAA CO2 Data Source...")
    co2_source = registry.get_source('co2_noaa')
    if co2_source:
        print(f"   ✅ CO2 source found: {co2_source.name}")
        print(f"   📊 Update frequency: {co2_source.update_frequency}")
        
        # Test data fetching
        try:
            print("   🔄 Fetching CO2 data...")
            success = co2_source.update()
            if success and co2_source.data:
                print(f"   ✅ CO2 data fetched: {len(co2_source.data)} data points")
                
                # Show sample data
                if len(co2_source.data) > 0:
                    latest = co2_source.data[-1]
                    print(f"   📈 Latest CO2: {latest.value} {latest.unit} ({latest.timestamp.strftime('%Y-%m-%d')})")
                    
                    # Show trend
                    if len(co2_source.data) >= 2:
                        first = co2_source.data[0]
                        last = co2_source.data[-1]
                        years = (last.timestamp - first.timestamp).days / 365.25
                        trend = (last.value - first.value) / years
                        print(f"   📊 Trend: {trend:.2f} ppm/year over {years:.1f} years")
            else:
                print("   ⚠️  CO2 data fetch failed or empty")
        except Exception as e:
            print(f"   ❌ CO2 data fetch error: {e}")
    else:
        print("   ❌ CO2 source not found")
    
    # Test NASA GISS temperature data source
    print("\n2. Testing NASA GISS Temperature Data Source...")
    temp_source = registry.get_source('temperature_nasa')
    if temp_source:
        print(f"   ✅ Temperature source found: {temp_source.name}")
        print(f"   📊 Update frequency: {temp_source.update_frequency}")
        
        # Test data fetching
        try:
            print("   🔄 Fetching temperature data...")
            success = temp_source.update()
            if success and temp_source.data:
                print(f"   ✅ Temperature data fetched: {len(temp_source.data)} data points")
                
                # Show sample data
                if len(temp_source.data) > 0:
                    latest = temp_source.data[-1]
                    print(f"   📈 Latest temperature: {latest.value} {latest.unit} ({latest.timestamp.strftime('%Y-%m-%d')})")
                    
                    # Show trend
                    if len(temp_source.data) >= 2:
                        first = temp_source.data[0]
                        last = temp_source.data[-1]
                        years = (last.timestamp - first.timestamp).days / 365.25
                        trend = (last.value - first.value) / years
                        print(f"   📊 Trend: {trend:.4f}°C/year over {years:.1f} years")
            else:
                print("   ⚠️  Temperature data fetch failed or empty")
        except Exception as e:
            print(f"   ❌ Temperature data fetch error: {e}")
    else:
        print("   ❌ Temperature source not found")
    
    # Test climate living figures
    print("\n3. Testing Climate Living Figures...")
    generator = LivingFigureGenerator()
    
    # Get climate data
    climate_data = registry.get_climate_data()
    
    if 'co2_noaa' in climate_data and climate_data['co2_noaa']:
        try:
            print("   🔄 Creating CO2 living figure...")
            co2_figure = generator.create_climate_figure("co2", climate_data['co2_noaa'])
            print(f"   ✅ CO2 figure created: {co2_figure.title}")
            print(f"   📊 Data points: {co2_figure.metadata['data_points']}")
            print(f"   🔄 Update frequency: {co2_figure.update_frequency}")
            
            # Save figure
            output_dir = Path("output")
            output_dir.mkdir(exist_ok=True)
            output_file = output_dir / f"climate_co2_figure_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            with open(output_file, 'w') as f:
                f.write(co2_figure.html_content)
            print(f"   💾 Saved to: {output_file}")
            
        except Exception as e:
            print(f"   ❌ CO2 figure creation error: {e}")
    
    if 'temperature_nasa' in climate_data and climate_data['temperature_nasa']:
        try:
            print("   🔄 Creating temperature living figure...")
            temp_figure = generator.create_climate_figure("temperature", climate_data['temperature_nasa'])
            print(f"   ✅ Temperature figure created: {temp_figure.title}")
            print(f"   📊 Data points: {temp_figure.metadata['data_points']}")
            print(f"   🔄 Update frequency: {temp_figure.update_frequency}")
            
            # Save figure
            output_file = output_dir / f"climate_temp_figure_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            with open(output_file, 'w') as f:
                f.write(temp_figure.html_content)
            print(f"   💾 Saved to: {output_file}")
            
        except Exception as e:
            print(f"   ❌ Temperature figure creation error: {e}")
    
    return registry

def test_ai_data_pipeline():
    """Test the complete AI data pipeline"""
    print("\n🤖 Testing AI Data Pipeline")
    print("=" * 50)
    
    # Initialize data source registry
    registry = DataSourceRegistry()
    
    # Test Papers With Code ImageNet data source
    print("\n1. Testing Papers With Code ImageNet Data Source...")
    imagenet_source = registry.get_source('imagenet_pwc')
    if imagenet_source:
        print(f"   ✅ ImageNet source found: {imagenet_source.name}")
        print(f"   📊 Update frequency: {imagenet_source.update_frequency}")
        
        # Test data fetching
        try:
            print("   🔄 Fetching ImageNet data...")
            success = imagenet_source.update()
            if success and imagenet_source.data:
                print(f"   ✅ ImageNet data fetched: {len(imagenet_source.data)} data points")
                
                # Show sample data
                if len(imagenet_source.data) > 0:
                    latest = imagenet_source.data[-1]
                    print(f"   📈 Latest model: {latest.model_name} ({latest.accuracy}% accuracy)")
                    print(f"   🔢 Parameters: {latest.parameters:,}")
            else:
                print("   ⚠️  ImageNet data fetch failed or empty")
        except Exception as e:
            print(f"   ❌ ImageNet data fetch error: {e}")
    else:
        print("   ❌ ImageNet source not found")
    
    # Test Semantic Scholar data source
    print("\n2. Testing Semantic Scholar Data Source...")
    scholar_source = registry.get_source('semantic_scholar')
    if scholar_source:
        print(f"   ✅ Semantic Scholar source found: {scholar_source.name}")
        print(f"   📊 Update frequency: {scholar_source.update_frequency}")
        
        # Test data fetching
        try:
            print("   🔄 Fetching citation data...")
            success = scholar_source.update()
            if success and scholar_source.data:
                print(f"   ✅ Citation data fetched: {len(scholar_source.data)} data points")
            else:
                print("   ⚠️  Citation data fetch failed or empty")
        except Exception as e:
            print(f"   ❌ Citation data fetch error: {e}")
    else:
        print("   ❌ Semantic Scholar source not found")
    
    # Test AI living figures
    print("\n3. Testing AI Living Figures...")
    generator = LivingFigureGenerator()
    
    # Get AI data
    ai_data = registry.get_ai_data()
    
    if 'imagenet_pwc' in ai_data and ai_data['imagenet_pwc']:
        try:
            print("   🔄 Creating ImageNet accuracy living figure...")
            imagenet_figure = generator.create_ai_figure("imagenet_accuracy", ai_data['imagenet_pwc'])
            print(f"   ✅ ImageNet figure created: {imagenet_figure.title}")
            print(f"   📊 Data points: {imagenet_figure.metadata['data_points']}")
            print(f"   🔄 Update frequency: {imagenet_figure.update_frequency}")
            
            # Save figure
            output_dir = Path("output")
            output_dir.mkdir(exist_ok=True)
            output_file = output_dir / f"ai_imagenet_figure_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            with open(output_file, 'w') as f:
                f.write(imagenet_figure.html_content)
            print(f"   💾 Saved to: {output_file}")
            
        except Exception as e:
            print(f"   ❌ ImageNet figure creation error: {e}")
    
    if 'semantic_scholar' in ai_data and ai_data['semantic_scholar']:
        try:
            print("   🔄 Creating citation network living figure...")
            citation_figure = generator.create_ai_figure("citation_network", ai_data['semantic_scholar'])
            print(f"   ✅ Citation figure created: {citation_figure.title}")
            print(f"   📊 Data points: {citation_figure.metadata['data_points']}")
            print(f"   🔄 Update frequency: {citation_figure.update_frequency}")
            
            # Save figure
            output_file = output_dir / f"ai_citation_figure_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            with open(output_file, 'w') as f:
                f.write(citation_figure.html_content)
            print(f"   💾 Saved to: {output_file}")
            
        except Exception as e:
            print(f"   ❌ Citation figure creation error: {e}")
    
    return registry

def test_data_parsers():
    """Test the data parsers with sample data"""
    print("\n🔧 Testing Data Parsers")
    print("=" * 50)
    
    # Test NOAA CO2 parser
    print("\n1. Testing NOAA CO2 Parser...")
    sample_co2_data = """# CO2 data from Mauna Loa Observatory
# Date, CO2 (ppm)
2020,1,1,2020.001,414.0
2020,6,15,2020.456,415.2
2021,1,1,2021.001,416.0
2021,6,15,2021.456,417.1
2022,1,1,2022.001,418.0
2022,6,15,2022.456,419.0
2023,1,1,2023.001,420.0
2023,6,15,2023.456,421.0
2024,1,1,2024.001,422.0
2024,6,15,2024.456,423.0
"""
    
    try:
        co2_points = parse_noaa_co2(sample_co2_data)
        print(f"   ✅ Parsed {len(co2_points)} CO2 data points")
        
        if co2_points:
            first = co2_points[0]
            last = co2_points[-1]
            print(f"   📊 Date range: {first['timestamp'].strftime('%Y-%m-%d')} to {last['timestamp'].strftime('%Y-%m-%d')}")
            print(f"   📈 CO2 range: {first['value']} to {last['value']} ppm")
            
            # Calculate trend
            years = (last['timestamp'] - first['timestamp']).days / 365.25
            trend = (last['value'] - first['value']) / years
            print(f"   📊 Trend: {trend:.2f} ppm/year")
    except Exception as e:
        print(f"   ❌ CO2 parser error: {e}")
    
    # Test NASA GISS parser
    print("\n2. Testing NASA GISS Temperature Parser...")
    sample_temp_data = """Year    Jan   Feb   Mar   Apr   May   Jun   Jul   Aug   Sep   Oct   Nov   Dec    J-D    D-N    DJF    MAM    JJA    SON    Year
2020     95    113   129   109    99    88    89    92    96   105   110   104    101    101    102     99     90    104    2020
2021     87    100   115   105    95    85    86    89    93   103   108   102     95     95     96     93     87    101     2021
2022     89    102   117   107    97    87    88    91    95   105   110   104     97     97     98     95     89    103     2022
2023     91    104   119   109    99    89    90    93    97   107   112   106     99     99    100     97     91    105     2023
2024     93    106   121   111   101    91    92    95    99   109   114   108    101    101    102     99     93    107     2024
"""
    
    try:
        temp_points = parse_giss_temperature(sample_temp_data)
        print(f"   ✅ Parsed {len(temp_points)} temperature data points")
        
        if temp_points:
            first = temp_points[0]
            last = temp_points[-1]
            print(f"   📊 Date range: {first['timestamp'].strftime('%Y-%m')} to {last['timestamp'].strftime('%Y-%m')}")
            print(f"   📈 Temperature range: {first['value']:.2f} to {last['value']:.2f}°C")
            
            # Calculate trend
            years = (last['timestamp'] - first['timestamp']).days / 365.25
            trend = (last['value'] - first['value']) / years
            print(f"   📊 Trend: {trend:.4f}°C/year")
    except Exception as e:
        print(f"   ❌ Temperature parser error: {e}")

def test_living_figures_with_sample_data():
    """Test living figures with sample data"""
    print("\n📈 Testing Living Figures with Sample Data")
    print("=" * 50)
    
    generator = LivingFigureGenerator()
    
    # Create sample climate data
    print("\n1. Creating Sample Climate Data...")
    sample_climate_data = []
    base_date = datetime(2020, 1, 1)
    
    for i in range(60):  # 5 years of monthly data
        date = base_date + timedelta(days=30*i)
        co2_value = 414.0 + i * 0.5  # Rising CO2
        temp_value = 0.5 + i * 0.02  # Rising temperature
        
        sample_climate_data.append(ClimateDataPoint(
            timestamp=date,
            value=co2_value,
            unit="ppm",
            source="Sample Data"
        ))
    
    print(f"   ✅ Created {len(sample_climate_data)} sample climate data points")
    
    # Create sample AI data
    print("\n2. Creating Sample AI Data...")
    sample_ai_data = []
    models = [
        ("AlexNet", 2012, 84.7, 60_000_000),
        ("VGGNet", 2014, 92.3, 138_000_000),
        ("ResNet", 2015, 96.4, 60_000_000),
        ("Inception-v4", 2016, 97.3, 55_000_000),
        ("SENet", 2017, 98.1, 146_000_000),
        ("EfficientNet", 2019, 98.7, 66_000_000),
        ("Vision Transformer", 2021, 99.0, 632_000_000),
        ("Current SOTA", 2024, 99.1, 1_000_000_000)
    ]
    
    for model_name, year, accuracy, parameters in models:
        sample_ai_data.append(AIDataPoint(
            timestamp=datetime(year, 1, 1),
            model_name=model_name,
            accuracy=accuracy,
            dataset="ImageNet",
            parameters=parameters
        ))
    
    print(f"   ✅ Created {len(sample_ai_data)} sample AI data points")
    
    # Test climate figures
    print("\n3. Testing Climate Living Figures...")
    try:
        co2_figure = generator.create_climate_figure("co2", sample_climate_data)
        print(f"   ✅ CO2 figure: {co2_figure.title}")
        
        # Save figure
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        output_file = output_dir / f"sample_co2_figure_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(output_file, 'w') as f:
            f.write(co2_figure.html_content)
        print(f"   💾 Saved to: {output_file}")
        
    except Exception as e:
        print(f"   ❌ CO2 figure error: {e}")
    
    # Test AI figures
    print("\n4. Testing AI Living Figures...")
    try:
        imagenet_figure = generator.create_ai_figure("imagenet_accuracy", sample_ai_data)
        print(f"   ✅ ImageNet figure: {imagenet_figure.title}")
        
        # Save figure
        output_file = output_dir / f"sample_imagenet_figure_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(output_file, 'w') as f:
            f.write(imagenet_figure.html_content)
        print(f"   💾 Saved to: {output_file}")
        
    except Exception as e:
        print(f"   ❌ ImageNet figure error: {e}")

def main():
    """Main test function"""
    print("🧪 Comprehensive Data Pipeline Test")
    print("=" * 60)
    print("Testing Climate and AI data pipelines before PDF processing")
    print("=" * 60)
    
    try:
        # Test data parsers first
        test_data_parsers()
        
        # Test climate data pipeline
        climate_registry = test_climate_data_pipeline()
        
        # Test AI data pipeline
        ai_registry = test_ai_data_pipeline()
        
        # Test living figures with sample data
        test_living_figures_with_sample_data()
        
        # Summary
        print("\n📊 Test Summary")
        print("=" * 50)
        
        # Climate data status
        climate_data = climate_registry.get_climate_data()
        climate_sources = len([k for k, v in climate_data.items() if v])
        print(f"🌡️  Climate Data Sources: {climate_sources}/2 working")
        
        # AI data status
        ai_data = ai_registry.get_ai_data()
        ai_sources = len([k for k, v in ai_data.items() if v])
        print(f"🤖 AI Data Sources: {ai_sources}/2 working")
        
        # Check output files
        output_dir = Path("output")
        if output_dir.exists():
            html_files = list(output_dir.glob("*.html"))
            print(f"📈 Living Figures Generated: {len(html_files)}")
            for file in html_files:
                print(f"   - {file.name}")
        
        print("\n✅ Data pipeline testing completed!")
        print("\n📝 Next Steps:")
        print("   1. Check generated HTML files in output/ directory")
        print("   2. Open HTML files in browser to verify visualizations")
        print("   3. Test with real PDFs once data pipelines are confirmed working")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
