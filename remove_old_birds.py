#!/usr/bin/env python3
"""
Remove Old Birds Script
Removes Eric, Sanne, and Nico from the dataset and creates a clean version
"""

import pandas as pd
import os

def remove_old_birds():
    """Remove the old three birds from the combined dataset"""
    print("Removing old birds (Eric, Sanne, Nico) from dataset...")
    
    if not os.path.exists("combined_bird_migration_2012_2024.csv"):
        print("Combined dataset not found")
        return
    
    # Load the dataset
    df = pd.read_csv("combined_bird_migration_2012_2024.csv")
    print(f"Original dataset: {len(df)} records")
    
    # Remove the old three birds
    old_birds = ['Eric', 'Sanne', 'Nico']
    
    # Check if these birds exist in the dataset
    if 'bird_id' in df.columns:
        old_records = df[df['bird_id'].isin(old_birds)]
        print(f"Found {len(old_records)} records for old birds: {old_birds}")
        
        # Remove old birds
        df_clean = df[~df['bird_id'].isin(old_birds)]
        print(f"After removing old birds: {len(df_clean)} records")
        
        # Save cleaned dataset
        df_clean.to_csv("combined_bird_migration_2012_2024_clean.csv", index=False)
        print("Saved cleaned dataset to: combined_bird_migration_2012_2024_clean.csv")
        
        # Show summary
        print("\nCleaned Dataset Summary:")
        print(f"Total records: {len(df_clean):,}")
        print(f"Unique birds: {df_clean['bird_id'].nunique()}")
        print(f"Date range: {df_clean['datetime'].min()} to {df_clean['datetime'].max()}")
        print(f"Data sources: {df_clean['data_source'].unique()}")
        
        # Show remaining birds
        remaining_birds = df_clean['bird_id'].unique()
        print(f"\nRemaining birds ({len(remaining_birds)}):")
        for bird in sorted(remaining_birds):
            count = len(df_clean[df_clean['bird_id'] == bird])
            print(f"  {bird}: {count:,} records")
        
        return df_clean
    else:
        print("No bird_id column found in dataset")
        return None

def update_app_to_use_clean_dataset():
    """Update the app to use the cleaned dataset"""
    print("\nUpdating app to use cleaned dataset...")
    
    # Read the current app.py
    with open("app.py", "r") as f:
        content = f.read()
    
    # Replace the dataset filename
    updated_content = content.replace(
        "combined_bird_migration_2012_2024.csv",
        "combined_bird_migration_2012_2024_clean.csv"
    )
    
    # Write back to app.py
    with open("app.py", "w") as f:
        f.write(updated_content)
    
    print("Updated app.py to use cleaned dataset")

def main():
    """Main function"""
    print("Removing Old Birds from Dataset")
    print("=" * 40)
    
    # Remove old birds
    clean_df = remove_old_birds()
    
    if clean_df is not None:
        # Update app to use cleaned dataset
        update_app_to_use_clean_dataset()
        
        print("\n" + "=" * 40)
        print("OLD BIRDS REMOVAL COMPLETE!")
        print("=" * 40)
        print("✅ Removed Eric, Sanne, and Nico from dataset")
        print("✅ Created cleaned dataset with remaining birds")
        print("✅ Updated app to use cleaned dataset")
        print("✅ Interactive visualizations will now show only new data")
        
        # Show what was removed
        print(f"\nRemoved birds: Eric, Sanne, Nico")
        print(f"Remaining birds: {clean_df['bird_id'].nunique()} unique species")
        print(f"Total records in cleaned dataset: {len(clean_df):,}")
    else:
        print("Failed to remove old birds")

if __name__ == "__main__":
    main()
