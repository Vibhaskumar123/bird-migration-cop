
import pandas as pd
import os

def diagnose_datasets():
    """Diagnose dataset loading issues"""
    print("="*60)
    print("DATASET DIAGNOSTICS")
    print("="*60)
    
    # Check bird migration dataset
    print("\n1. BIRD MIGRATION DATASET")
    print("-"*60)
    
    bird_files = [
        "combined_bird_migration_2012_2024_clean.csv",
        "combined_bird_migration_2012_2024.csv",
        "large_bird_tracking_2012_2024.csv",
        "bird_tracking.csv"
    ]
    
    bird_data = None
    for filename in bird_files:
        if os.path.exists(filename):
            print(f"✓ Found: {filename}")
            try:
                df = pd.read_csv(filename)
                print(f"  - Records: {len(df):,}")
                print(f"  - Columns: {list(df.columns)}")
                
                # Check for datetime column
                datetime_cols = [col for col in df.columns if 'date' in col.lower() or 'time' in col.lower()]
                if datetime_cols:
                    print(f"  - DateTime columns: {datetime_cols}")
                    df['datetime'] = pd.to_datetime(df[datetime_cols[0]], errors='coerce')
                    df['year'] = df['datetime'].dt.year
                    years = sorted(df['year'].dropna().unique())
                    print(f"  - Years available: {years}")
                    print(f"  - Records per year:")
                    for year in years:
                        count = len(df[df['year'] == year])
                        print(f"    {year}: {count:,} records")
                
                bird_data = df
                break
            except Exception as e:
                print(f"  ✗ Error loading: {e}")
        else:
            print(f"✗ Not found: {filename}")
    
    if bird_data is None:
        print("\n⚠ WARNING: No bird migration dataset found!")
    
    # Check carbon emissions dataset
    print("\n2. CARBON EMISSIONS DATASET")
    print("-"*60)
    
    carbon_files = [
        "carbon_emissions_2012_2024.csv",
        "carbon_emissions.csv"
    ]
    
    carbon_data = None
    for filename in carbon_files:
        if os.path.exists(filename):
            print(f"✓ Found: {filename}")
            try:
                df = pd.read_csv(filename)
                print(f"  - Records: {len(df):,}")
                print(f"  - Columns: {list(df.columns)}")
                
                # Check for datetime column
                datetime_cols = [col for col in df.columns if 'date' in col.lower() or 'time' in col.lower()]
                if datetime_cols:
                    print(f"  - DateTime columns: {datetime_cols}")
                    df['datetime'] = pd.to_datetime(df[datetime_cols[0]], errors='coerce')
                    df['year'] = df['datetime'].dt.year
                    years = sorted(df['year'].dropna().unique())
                    print(f"  - Years available: {years}")
                    print(f"  - Records per year:")
                    for year in years:
                        count = len(df[df['year'] == year])
                        print(f"    {year}: {count:,} records")
                
                carbon_data = df
                break
            except Exception as e:
                print(f"  ✗ Error loading: {e}")
        else:
            print(f"✗ Not found: {filename}")
    
    if carbon_data is None:
        print("\n⚠ WARNING: No carbon emissions dataset found!")
    
    # Summary
    print("\n" + "="*60)
    print("DIAGNOSTIC SUMMARY")
    print("="*60)
    print(f"Bird Migration Data: {'Found' if bird_data is not None else 'Missing'}")
    print(f"Carbon Emissions Data: {'Found' if carbon_data is not None else 'Missing'}")
    
    return bird_data, carbon_data
