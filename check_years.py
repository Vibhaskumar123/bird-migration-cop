import pandas as pd

try:
    # Read the CSV file
    df = pd.read_csv('combined_bird_migration_2012_2024_clean.csv')
    
    # Print column names to verify
    print("Columns in the dataset:", df.columns.tolist())
    
    # Check if 'year' column exists and print unique years
    if 'year' in df.columns:
        years = sorted(df['year'].unique())
        print(f"Available years: {years}")
        
        # Print the number of records per year
        print("\nNumber of records per year:")
        print(df['year'].value_counts().sort_index())
    else:
        # If no 'year' column, check if it can be extracted from 'datetime'
        if 'datetime' in df.columns:
            df['datetime'] = pd.to_datetime(df['datetime'])
            df['year'] = df['datetime'].dt.year
            years = sorted(df['year'].unique())
            print(f"Available years (from datetime): {years}")
            print("\nNumber of records per year:")
            print(df['year'].value_counts().sort_index())
        else:
            print("No 'year' or 'datetime' column found in the dataset")
    
except Exception as e:
    print(f"Error: {e}")
