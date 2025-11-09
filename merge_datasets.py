#!/usr/bin/env python3
"""
Dataset Merger
Combines and cleans data from multiple bird migration sources
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def load_all_datasets():
    """
    Load all available datasets
    """
    datasets = {}
    
    # Load original small dataset
    if os.path.exists("bird_tracking.csv"):
        datasets['original'] = pd.read_csv("bird_tracking.csv")
        print(f"Loaded original dataset: {len(datasets['original'])} records")
    
    # Load large Movebank-style dataset
    if os.path.exists("large_bird_tracking_2012_2024.csv"):
        datasets['movebank'] = pd.read_csv("large_bird_tracking_2012_2024.csv")
        print(f"Loaded Movebank dataset: {len(datasets['movebank'])} records")
    
    # Load eBird dataset
    if os.path.exists("ebird_observations_2012_2024.csv"):
        datasets['ebird'] = pd.read_csv("ebird_observations_2012_2024.csv")
        print(f"Loaded eBird dataset: {len(datasets['ebird'])} records")
    
    # Load BirdCast dataset
    if os.path.exists("birdcast_radar_2013_2024.csv"):
        datasets['birdcast'] = pd.read_csv("birdcast_radar_2013_2024.csv")
        print(f"Loaded BirdCast dataset: {len(datasets['birdcast'])} records")
    
    return datasets

def standardize_tracking_data(df, source_name):
    """
    Standardize tracking data format across different sources
    """
    print(f"Standardizing {source_name} dataset...")
    
    # Convert date_time to datetime
    if 'date_time' in df.columns:
        df['datetime'] = pd.to_datetime(df['date_time']).dt.tz_localize(None)
    elif 'obsDt' in df.columns:
        df['datetime'] = pd.to_datetime(df['obsDt']).dt.tz_localize(None)
    elif 'date' in df.columns:
        df['datetime'] = pd.to_datetime(df['date']).dt.tz_localize(None)
    
    # Standardize column names
    standardized = pd.DataFrame()
    
    # Essential columns
    if 'latitude' in df.columns:
        standardized['latitude'] = df['latitude']
    elif 'lat' in df.columns:
        standardized['latitude'] = df['lat']
    
    if 'longitude' in df.columns:
        standardized['longitude'] = df['longitude']
    elif 'lng' in df.columns:
        standardized['longitude'] = df['lng']
    
    if 'datetime' in df.columns:
        standardized['datetime'] = df['datetime']
    
    # Bird identification
    if 'bird_name' in df.columns:
        standardized['bird_id'] = df['bird_name']
    elif 'speciesCode' in df.columns:
        standardized['bird_id'] = df['speciesCode']
    elif 'comName' in df.columns:
        standardized['bird_id'] = df['comName']
    elif 'region_code' in df.columns:
        standardized['bird_id'] = f"Radar_{df['region_code']}"
    
    # Speed data
    if 'speed_2d' in df.columns:
        standardized['speed_ms'] = df['speed_2d']
    elif 'mean_speed_ms' in df.columns:
        standardized['speed_ms'] = df['mean_speed_ms']
    else:
        standardized['speed_ms'] = np.nan
    
    # Altitude data
    if 'altitude' in df.columns:
        standardized['altitude_m'] = df['altitude']
    elif 'mean_altitude_m' in df.columns:
        standardized['altitude_m'] = df['mean_altitude_m']
    else:
        standardized['altitude_m'] = np.nan
    
    # Direction data
    if 'direction' in df.columns:
        standardized['direction_deg'] = df['direction']
    elif 'mean_direction_deg' in df.columns:
        standardized['direction_deg'] = df['mean_direction_deg']
    else:
        standardized['direction_deg'] = np.nan
    
    # Add source information
    standardized['data_source'] = source_name
    
    # Add abundance/activity data
    if 'howMany' in df.columns:
        standardized['abundance'] = df['howMany']
    elif 'total_birds' in df.columns:
        standardized['abundance'] = df['total_birds']
    else:
        standardized['abundance'] = 1  # Individual tracking points
    
    return standardized

def create_combined_dataset():
    """
    Create a combined dataset from all available sources
    """
    print("Loading all datasets...")
    datasets = load_all_datasets()
    
    if not datasets:
        print("No datasets found. Please run the download scripts first.")
        return None
    
    # Standardize each dataset
    standardized_datasets = []
    
    for source_name, df in datasets.items():
        try:
            standardized = standardize_tracking_data(df, source_name)
            standardized_datasets.append(standardized)
            print(f"Standardized {source_name}: {len(standardized)} records")
        except Exception as e:
            print(f"Error standardizing {source_name}: {e}")
    
    if not standardized_datasets:
        print("No datasets could be standardized.")
        return None
    
    # Combine all datasets
    print("Combining all datasets...")
    combined_df = pd.concat(standardized_datasets, ignore_index=True)
    
    # Sort by datetime
    combined_df = combined_df.sort_values('datetime')
    
    # Remove duplicates (same location, time, and bird)
    print("Removing duplicates...")
    initial_count = len(combined_df)
    combined_df = combined_df.drop_duplicates(subset=['datetime', 'latitude', 'longitude', 'bird_id'])
    final_count = len(combined_df)
    print(f"Removed {initial_count - final_count} duplicate records")
    
    # Add derived columns
    print("Adding derived columns...")
    
    # Date components
    combined_df['year'] = combined_df['datetime'].dt.year
    combined_df['month'] = combined_df['datetime'].dt.month
    combined_df['day_of_year'] = combined_df['datetime'].dt.dayofyear
    combined_df['hour'] = combined_df['datetime'].dt.hour
    
    # Season classification
    def get_season(day_of_year):
        if 60 <= day_of_year <= 150:
            return 'spring_migration'
        elif 220 <= day_of_year <= 300:
            return 'fall_migration'
        elif 335 <= day_of_year or day_of_year <= 60:
            return 'winter'
        else:
            return 'summer_breeding'
    
    combined_df['season'] = combined_df['day_of_year'].apply(get_season)
    
    # Geographic regions
    def get_region(lat, lon):
        if 40 <= lat <= 70 and -20 <= lon <= 20:
            return 'Europe'
        elif 25 <= lat <= 50 and -125 <= lon <= -65:
            return 'North_America'
        elif 30 <= lat <= 50 and -80 <= lon <= -50:
            return 'Eastern_North_America'
        else:
            return 'Other'
    
    combined_df['region'] = combined_df.apply(lambda x: get_region(x['latitude'], x['longitude']), axis=1)
    
    # Data quality indicators
    combined_df['has_speed'] = ~combined_df['speed_ms'].isna()
    combined_df['has_altitude'] = ~combined_df['altitude_m'].isna()
    combined_df['has_direction'] = ~combined_df['direction_deg'].isna()
    
    return combined_df

def analyze_combined_dataset(df):
    """
    Analyze the combined dataset and provide summary statistics
    """
    print("\n" + "="*60)
    print("COMBINED DATASET ANALYSIS")
    print("="*60)
    
    print(f"Total records: {len(df):,}")
    print(f"Date range: {df['datetime'].min()} to {df['datetime'].max()}")
    print(f"Number of unique birds/species: {df['bird_id'].nunique()}")
    print(f"Number of data sources: {df['data_source'].nunique()}")
    
    print(f"\nGeographic coverage:")
    print(f"  Latitude: {df['latitude'].min():.2f} to {df['latitude'].max():.2f}")
    print(f"  Longitude: {df['longitude'].min():.2f} to {df['longitude'].max():.2f}")
    
    print(f"\nData sources breakdown:")
    source_summary = df.groupby('data_source').agg({
        'bird_id': 'nunique',
        'datetime': ['min', 'max', 'count'],
        'abundance': 'sum'
    }).round(2)
    source_summary.columns = ['Unique_Birds', 'Start_Date', 'End_Date', 'Records', 'Total_Abundance']
    print(source_summary)
    
    print(f"\nSeasonal distribution:")
    season_summary = df.groupby('season').agg({
        'bird_id': 'nunique',
        'datetime': 'count',
        'abundance': 'sum'
    }).round(2)
    season_summary.columns = ['Unique_Birds', 'Records', 'Total_Abundance']
    print(season_summary)
    
    print(f"\nRegional distribution:")
    region_summary = df.groupby('region').agg({
        'bird_id': 'nunique',
        'datetime': 'count',
        'abundance': 'sum'
    }).round(2)
    region_summary.columns = ['Unique_Birds', 'Records', 'Total_Abundance']
    print(region_summary)
    
    print(f"\nData quality:")
    print(f"  Records with speed data: {df['has_speed'].sum():,} ({df['has_speed'].mean()*100:.1f}%)")
    print(f"  Records with altitude data: {df['has_altitude'].sum():,} ({df['has_altitude'].mean()*100:.1f}%)")
    print(f"  Records with direction data: {df['has_direction'].sum():,} ({df['has_direction'].mean()*100:.1f}%)")
    
    if df['speed_ms'].notna().any():
        print(f"\nSpeed statistics (m/s):")
        print(f"  Mean: {df['speed_ms'].mean():.2f}")
        print(f"  Median: {df['speed_ms'].median():.2f}")
        print(f"  Max: {df['speed_ms'].max():.2f}")
    
    if df['altitude_m'].notna().any():
        print(f"\nAltitude statistics (m):")
        print(f"  Mean: {df['altitude_m'].mean():.0f}")
        print(f"  Median: {df['altitude_m'].median():.0f}")
        print(f"  Max: {df['altitude_m'].max():.0f}")

def main():
    """
    Main function to create and analyze the combined dataset
    """
    print("Creating combined bird migration dataset...")
    
    # Create combined dataset
    combined_df = create_combined_dataset()
    
    if combined_df is None:
        print("Failed to create combined dataset.")
        return
    
    # Save combined dataset
    output_file = "combined_bird_migration_2012_2024.csv"
    combined_df.to_csv(output_file, index=False)
    print(f"\nSaved combined dataset to {output_file}")
    
    # Analyze the dataset
    analyze_combined_dataset(combined_df)
    
    # Create summary report
    report_file = "dataset_summary_report.txt"
    with open(report_file, 'w') as f:
        f.write("BIRD MIGRATION DATASET SUMMARY REPORT\n")
        f.write("="*50 + "\n\n")
        f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"Total records: {len(combined_df):,}\n")
        f.write(f"Date range: {combined_df['datetime'].min()} to {combined_df['datetime'].max()}\n")
        f.write(f"Unique birds/species: {combined_df['bird_id'].nunique()}\n")
        f.write(f"Data sources: {', '.join(combined_df['data_source'].unique())}\n\n")
        
        f.write("GEOGRAPHIC COVERAGE:\n")
        f.write(f"Latitude: {combined_df['latitude'].min():.2f} to {combined_df['latitude'].max():.2f}\n")
        f.write(f"Longitude: {combined_df['longitude'].min():.2f} to {combined_df['longitude'].max():.2f}\n\n")
        
        f.write("DATA QUALITY:\n")
        f.write(f"Records with speed data: {combined_df['has_speed'].sum():,} ({combined_df['has_speed'].mean()*100:.1f}%)\n")
        f.write(f"Records with altitude data: {combined_df['has_altitude'].sum():,} ({combined_df['has_altitude'].mean()*100:.1f}%)\n")
        f.write(f"Records with direction data: {combined_df['has_direction'].sum():,} ({combined_df['has_direction'].mean()*100:.1f}%)\n")
    
    print(f"\nSummary report saved to {report_file}")

if __name__ == "__main__":
    main()
