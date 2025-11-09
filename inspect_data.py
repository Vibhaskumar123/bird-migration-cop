import pandas as pd
import os

def inspect_file(filepath, name):
    print(f"\n=== {name} ===")
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return
    
    try:
        # Try reading with default parameters first
        df = pd.read_csv(filepath)
        print(f"Shape: {df.shape}")
        print("\nColumns:")
        print(df.columns.tolist())
        print("\nFirst 3 rows:")
        print(df.head(3).to_string())
        print("\nData types:")
        print(df.dtypes)
        
        # Check for datetime columns
        for col in df.columns:
            if 'date' in col.lower() or 'time' in col.lower():
                print(f"\nDate column found: {col}")
                print(f"Date range: {df[col].min()} to {df[col].max()}")
                
        # Check for numeric columns
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
        print("\nNumeric columns:", numeric_cols.tolist())
        
    except Exception as e:
        print(f"Error reading {filepath}: {str(e)}")

# Inspect bird data
inspect_file("combined_bird_migration_2012_2024_clean.csv", "Bird Migration Data")

# Inspect carbon data
inspect_file("carbon_emissions_2012_2024.csv", "Carbon Emissions Data")
