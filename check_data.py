
import pandas as pd
import os

print("="*60)
print("DATASET DIAGNOSTIC CHECK")
print("="*60)

# Check current directory
print(f"\nCurrent directory: {os.getcwd()}")
print(f"\nFiles in directory:")
for file in os.listdir('.'):
    if file.endswith('.csv'):
        size = os.path.getsize(file) / (1024*1024)  # Size in MB
        print(f"  ✓ {file} ({size:.2f} MB)")

# Check carbon emissions file
print("\n" + "="*60)
print("CARBON EMISSIONS DATA")
print("="*60)

carbon_file = "carbon_emissions_2012_2024.csv"
if os.path.exists(carbon_file):
    print(f"✓ File exists: {carbon_file}")
    try:
        df = pd.read_csv(carbon_file)
        print(f"✓ Successfully loaded")
        print(f"  - Total records: {len(df):,}")
        print(f"  - Columns: {list(df.columns)}")
        print(f"  - Years: {sorted(df['year'].unique())}")
        print(f"  - Countries: {df['country_name'].nunique()}")
        print(f"\nFirst few records:")
        print(df.head(3))
        print(f"\nSample data for 2024:")
        df_2024 = df[df['year'] == 2024]
        print(f"  - Records for 2024: {len(df_2024)}")
        if len(df_2024) > 0:
            print(df_2024.head(3))
    except Exception as e:
        print(f"✗ Error loading: {e}")
        import traceback
        traceback.print_exc()
else:
    print(f"✗ File not found: {carbon_file}")

# Check bird migration file
print("\n" + "="*60)
print("BIRD MIGRATION DATA")
print("="*60)

bird_files = [
    "combined_bird_migration_2012_2024_clean.csv",
    "combined_bird_migration_2012_2024.csv",
    "bird_tracking.csv"
]

bird_found = False
for bird_file in bird_files:
    if os.path.exists(bird_file):
        print(f"✓ File exists: {bird_file}")
        bird_found = True
        try:
            df = pd.read_csv(bird_file, nrows=5)  # Just read first 5 rows
            print(f"✓ Successfully loaded (sample)")
            print(f"  - Columns: {list(df.columns)}")
            print(f"\nFirst few records:")
            print(df.head(3))
            
            # Try to load full file
            df_full = pd.read_csv(bird_file)
            print(f"  - Total records: {len(df_full):,}")
            
            # Check for date columns
            date_cols = [col for col in df_full.columns if 'date' in col.lower() or 'time' in col.lower()]
            if date_cols:
                print(f"  - Date columns: {date_cols}")
        except Exception as e:
            print(f"✗ Error loading: {e}")
        break

if not bird_found:
    print("✗ No bird migration file found")

print("\n" + "="*60)
