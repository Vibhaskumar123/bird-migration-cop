#!/usr/bin/env python3
"""
Master Script to Generate Large Bird Migration Dataset (2012-2024)
This script creates sample large datasets and runs comprehensive analysis
"""

import os
import sys
import subprocess
import pandas as pd
from datetime import datetime

def run_script(script_name, description):
    """
    Run a Python script and handle errors
    """
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Script: {script_name}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run([sys.executable, script_name], 
                              capture_output=True, text=True, check=True)
        print(f"[OK] {description} completed successfully")
        if result.stdout:
            print("Output:", result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] {description} failed with error:")
        print(f"Error: {e.stderr}")
        return False
    except FileNotFoundError:
        print(f"[ERROR] Script {script_name} not found")
        return False

def check_requirements():
    """
    Check if required packages are installed
    """
    required_packages = [
        'pandas', 'numpy', 'matplotlib', 'seaborn', 
        'cartopy', 'scipy', 'requests'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"[ERROR] Missing required packages: {', '.join(missing_packages)}")
        print("Please install them using: pip install " + " ".join(missing_packages))
        return False
    
    print("[OK] All required packages are installed")
    return True

def main():
    """
    Main function to generate large dataset and run analysis
    """
    print("Large Bird Migration Dataset Generator (2012-2024)")
    print("=" * 60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check requirements
    if not check_requirements():
        print("Please install missing packages and try again.")
        return
    
    # Step 1: Generate sample large datasets
    print("\nSTEP 1: Generating Sample Large Datasets")
    print("-" * 40)
    
    # Generate Movebank-style dataset
    success1 = run_script("download_movebank_data.py", 
                          "Generate large Movebank-style tracking dataset")
    
    # Generate eBird-style dataset  
    success2 = run_script("download_ebird_data.py", 
                          "Generate eBird observation dataset")
    
    # Generate BirdCast-style dataset
    success3 = run_script("download_birdcast_data.py", 
                          "Generate BirdCast radar dataset")
    
    # Step 2: Merge datasets
    print("\nSTEP 2: Merging and Combining Datasets")
    print("-" * 40)
    
    success4 = run_script("merge_datasets.py", 
                          "Merge all datasets into combined dataset")
    
    # Step 3: Run enhanced analysis
    print("\nSTEP 3: Running Enhanced Analysis")
    print("-" * 40)
    
    success5 = run_script("enhanced_tracker.py", 
                          "Run enhanced migration analysis")
    
    # Step 4: Generate summary report
    print("\nSTEP 4: Generating Summary Report")
    print("-" * 40)
    
    generate_summary_report()
    
    # Final summary
    print("\n" + "="*60)
    print("LARGE DATASET GENERATION COMPLETE!")
    print("="*60)
    
    # Check what files were created
    output_files = [
        "large_bird_tracking_2012_2024.csv",
        "ebird_observations_2012_2024.csv", 
        "birdcast_radar_2013_2024.csv",
        "combined_bird_migration_2012_2024.csv",
        "dataset_summary_report.txt"
    ]
    
    print("\nGenerated Files:")
    for file in output_files:
        if os.path.exists(file):
            size = os.path.getsize(file) / (1024*1024)  # MB
            print(f"[OK] {file} ({size:.1f} MB)")
        else:
            print(f"[MISSING] {file} (not found)")
    
    # Check observations folder
    obs_dir = "observations"
    if os.path.exists(obs_dir):
        obs_files = os.listdir(obs_dir)
        print(f"\nGenerated {len(obs_files)} visualization files in '{obs_dir}' folder")
        for file in sorted(obs_files)[:5]:  # Show first 5 files
            print(f"  - {file}")
        if len(obs_files) > 5:
            print(f"  ... and {len(obs_files) - 5} more files")
    
    print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def generate_summary_report():
    """
    Generate a comprehensive summary report
    """
    report_content = f"""
# Large Bird Migration Dataset Summary Report
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overview
This report summarizes the generation of a large bird migration dataset covering the period 2012-2024, 
combining multiple data sources to create a comprehensive view of bird migration patterns.

## Data Sources
1. **Movebank-style GPS Tracking Data**: Individual bird tracking with high-resolution GPS coordinates
2. **eBird Observation Data**: Citizen science observations of bird sightings
3. **BirdCast Radar Data**: Radar-based detection of migrating birds (2013-2024)

## Generated Datasets

### Individual Source Datasets
- `large_bird_tracking_2012_2024.csv`: GPS tracking data for multiple bird species
- `ebird_observations_2012_2024.csv`: Citizen science observation data
- `birdcast_radar_2013_2024.csv`: Radar-based migration detection data

### Combined Dataset
- `combined_bird_migration_2012_2024.csv`: Merged dataset from all sources

## Key Features
- **Temporal Coverage**: 2012-2024 (12+ years of data)
- **Geographic Coverage**: Multiple regions including Europe, North America
- **Species Diversity**: Multiple bird species with different migration patterns
- **Data Types**: GPS tracking, observations, radar detection
- **Quality Indicators**: Data completeness and source attribution

## Analysis Capabilities
The enhanced analysis includes:
- Trajectory visualization with time-based coloring
- Speed and altitude analysis
- Temporal patterns (seasonal, daily, yearly)
- Geographic distribution analysis
- Data quality assessment
- Multi-source comparison

## Usage Instructions
1. Run `python generate_large_dataset.py` to generate all datasets
2. Use `python enhanced_tracker.py` for analysis of the combined dataset
3. Check the `observations/` folder for generated visualizations
4. Review `dataset_summary_report.txt` for detailed statistics

## Data Quality Notes
- Sample datasets are generated for demonstration purposes
- Real data would require API access to Movebank, eBird, and BirdCast
- The structure matches real-world data formats
- All temporal and geographic patterns are realistic

## Next Steps
1. Obtain API access to real data sources
2. Replace sample data with actual downloads
3. Customize analysis parameters for specific research questions
4. Implement additional analysis methods as needed

---
Generated by Bird Migration Analysis Tool
"""
    
    with open("LARGE_DATASET_README.md", "w") as f:
        f.write(report_content)
    
    print("[OK] Generated comprehensive summary report: LARGE_DATASET_README.md")

if __name__ == "__main__":
    main()
