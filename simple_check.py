
import os
import sys

print("="*60)
print("SIMPLE FILE CHECK")
print("="*60)
print(f"Python version: {sys.version}")
print(f"Current directory: {os.getcwd()}")
print()

# List all files
print("All files in directory:")
all_files = os.listdir('.')
for f in sorted(all_files):
    if os.path.isfile(f):
        size = os.path.getsize(f)
        print(f"  {f} ({size:,} bytes)")

print()
print("="*60)

# Check for CSV files specifically
csv_files = [f for f in all_files if f.endswith('.csv')]
print(f"Found {len(csv_files)} CSV files:")
for csv in csv_files:
    print(f"  ✓ {csv}")

print()
print("="*60)

# Try to import pandas
try:
    import pandas as pd
    print("✓ Pandas is installed")
    print(f"  Version: {pd.__version__}")
except ImportError as e:
    print("✗ Pandas is NOT installed")
    print(f"  Error: {e}")
    print("\nPlease install pandas:")
    print("  pip install pandas")
    sys.exit(1)

print()
print("="*60)

# Try to load carbon emissions
carbon_file = "carbon_emissions_2012_2024.csv"
print(f"Attempting to load: {carbon_file}")

if os.path.exists(carbon_file):
    print(f"✓ File exists")
    try:
        print("  Reading first line...")
        with open(carbon_file, 'r') as f:
            first_line = f.readline()
            print(f"  First line: {first_line[:100]}")
        
        print("  Loading with pandas...")
        df = pd.read_csv(carbon_file, nrows=5)
        print(f"✓ Successfully loaded {len(df)} sample rows")
        print(f"  Columns: {list(df.columns)}")
        print("\n  Sample data:")
        print(df)
    except Exception as e:
        print(f"✗ Error loading file:")
        print(f"  {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
else:
    print(f"✗ File does not exist: {carbon_file}")

print()
print("="*60)
