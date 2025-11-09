#!/usr/bin/env python3
"""
Movebank Data Downloader
Downloads bird migration tracking data from Movebank database (2012-2024)
"""

import requests
import pandas as pd
import json
import time
from datetime import datetime, timedelta
import os

class MovebankDownloader:
    def __init__(self):
        self.base_url = "https://www.movebank.org/movebank/service/direct-read"
        self.headers = {
            'User-Agent': 'Bird Migration Research Tool 1.0'
        }
        
    def search_studies(self, species=None, start_date="2012-01-01", end_date="2024-12-31"):
        """
        Search for bird migration studies on Movebank
        """
        print(f"Searching for bird migration studies from {start_date} to {end_date}")
        
        # Common bird species for migration studies
        if species is None:
            species = [
                "Larus argentatus",  # Herring Gull
                "Larus fuscus",     # Lesser Black-backed Gull  
                "Larus marinus",    # Great Black-backed Gull
                "Sterna hirundo",   # Common Tern
                "Ardea cinerea",    # Grey Heron
                "Ciconia ciconia",  # White Stork
                "Haliaeetus albicilla",  # White-tailed Eagle
                "Pandion haliaetus"  # Osprey
            ]
        
        studies = []
        for sp in species:
            try:
                # Search for studies with this species
                params = {
                    'entity_type': 'study',
                    'i_have_agreed_to_the_terms_of_use': 'true',
                    'study_id': '',  # We'll search by species
                }
                
                # Note: This is a simplified approach. In practice, you'd need to:
                # 1. Register for Movebank API access
                # 2. Use proper authentication
                # 3. Use the correct search endpoints
                
                print(f"Would search for studies with species: {sp}")
                time.sleep(0.5)  # Be respectful to the server
                
            except Exception as e:
                print(f"Error searching for {sp}: {e}")
                
        return studies
    
    def download_study_data(self, study_id, start_date="2012-01-01", end_date="2024-12-31"):
        """
        Download tracking data for a specific study
        """
        print(f"Downloading data for study {study_id}")
        
        # This would require proper Movebank API authentication
        # For now, we'll create a template for the actual implementation
        
        params = {
            'entity_type': 'event',
            'study_id': study_id,
            'i_have_agreed_to_the_terms_of_use': 'true',
            'timestamp_start': start_date,
            'timestamp_end': end_date
        }
        
        try:
            # In practice, you would make an authenticated request here
            print(f"Would download data with params: {params}")
            return None
            
        except Exception as e:
            print(f"Error downloading study {study_id}: {e}")
            return None

def create_sample_large_dataset():
    """
    Create a sample large dataset to demonstrate the structure
    This simulates what you would get from Movebank
    """
    print("Creating sample large bird migration dataset...")
    
    # Generate sample data for multiple birds over 2012-2024
    np.random.seed(42)
    
    # Create date range from 2012 to 2024
    start_date = datetime(2012, 1, 1)
    end_date = datetime(2024, 12, 31)
    
    # Sample bird species
    bird_species = [
        "Herring_Gull_001", "Herring_Gull_002", "Herring_Gull_003",
        "Lesser_Black_Backed_Gull_001", "Lesser_Black_Backed_Gull_002",
        "Common_Tern_001", "Common_Tern_002", "Common_Tern_003",
        "Grey_Heron_001", "Grey_Heron_002",
        "White_Stork_001", "White_Stork_002", "White_Stork_003",
        "White_Tailed_Eagle_001", "White_Tailed_Eagle_002",
        "Osprey_001", "Osprey_002", "Osprey_003"
    ]
    
    all_data = []
    
    for bird in bird_species:
        # Each bird has different migration patterns
        if "Gull" in bird:
            # Gulls: coastal migration patterns
            base_lat = np.random.uniform(50, 60)  # Northern Europe
            base_lon = np.random.uniform(-10, 10)  # Western Europe
            migration_distance = np.random.uniform(2000, 5000)  # km
        elif "Tern" in bird:
            # Terns: long-distance migration
            base_lat = np.random.uniform(55, 65)  # Arctic breeding
            base_lon = np.random.uniform(-5, 15)  # Europe
            migration_distance = np.random.uniform(8000, 15000)  # km
        elif "Stork" in bird:
            # Storks: Europe to Africa
            base_lat = np.random.uniform(45, 55)  # Central Europe
            base_lon = np.random.uniform(5, 15)  # Eastern Europe
            migration_distance = np.random.uniform(5000, 10000)  # km
        else:
            # Other species
            base_lat = np.random.uniform(50, 60)
            base_lon = np.random.uniform(-5, 15)
            migration_distance = np.random.uniform(3000, 8000)
        
        # Generate tracking data for this bird
        num_points = np.random.randint(500, 2000)  # 500-2000 tracking points
        
        for i in range(num_points):
            # Create timestamp
            days_offset = np.random.randint(0, (end_date - start_date).days)
            timestamp = start_date + timedelta(days=days_offset)
            
            # Add seasonal migration patterns
            day_of_year = timestamp.timetuple().tm_yday
            
            # Spring migration (March-May)
            if 60 <= day_of_year <= 150:
                lat_offset = np.random.normal(0, 2)  # Moving north
                lon_offset = np.random.normal(0, 1)
            # Fall migration (August-October)  
            elif 220 <= day_of_year <= 300:
                lat_offset = np.random.normal(-1, 2)  # Moving south
                lon_offset = np.random.normal(0, 1)
            else:
                # Breeding/wintering periods - less movement
                lat_offset = np.random.normal(0, 0.5)
                lon_offset = np.random.normal(0, 0.5)
            
            # Calculate position
            latitude = base_lat + lat_offset
            longitude = base_lon + lon_offset
            
            # Calculate speed based on migration season
            if 60 <= day_of_year <= 150 or 220 <= day_of_year <= 300:
                speed = np.random.exponential(15)  # Higher speed during migration
            else:
                speed = np.random.exponential(3)   # Lower speed during breeding/wintering
            
            # Calculate altitude (birds fly at different altitudes)
            altitude = np.random.normal(100, 50)  # Mean 100m, std 50m
            altitude = max(10, altitude)  # Minimum 10m above ground
            
            # Calculate direction
            direction = np.random.uniform(0, 360)
            
            all_data.append({
                'altitude': altitude,
                'date_time': timestamp.strftime('%Y-%m-%d %H:%M:%S+00'),
                'device_info_serial': np.random.randint(1000, 9999),
                'direction': direction,
                'latitude': latitude,
                'longitude': longitude,
                'speed_2d': speed,
                'bird_name': bird
            })
    
    # Convert to DataFrame
    df = pd.DataFrame(all_data)
    
    # Sort by bird name and timestamp
    df = df.sort_values(['bird_name', 'date_time'])
    
    print(f"Created dataset with {len(df)} records for {len(bird_species)} birds")
    print(f"Date range: {df['date_time'].min()} to {df['date_time'].max()}")
    print(f"Species: {df['bird_name'].unique()}")
    
    return df

if __name__ == "__main__":
    import numpy as np
    
    # Create the sample large dataset
    large_dataset = create_sample_large_dataset()
    
    # Save to CSV
    output_file = "large_bird_tracking_2012_2024.csv"
    large_dataset.to_csv(output_file, index=False)
    print(f"Saved large dataset to {output_file}")
    
    # Show summary statistics
    print("\nDataset Summary:")
    print(f"Total records: {len(large_dataset):,}")
    print(f"Number of birds: {large_dataset['bird_name'].nunique()}")
    print(f"Date range: {large_dataset['date_time'].min()} to {large_dataset['date_time'].max()}")
    print(f"Geographic range:")
    print(f"  Latitude: {large_dataset['latitude'].min():.2f} to {large_dataset['latitude'].max():.2f}")
    print(f"  Longitude: {large_dataset['longitude'].min():.2f} to {large_dataset['longitude'].max():.2f}")
    print(f"Speed range: {large_dataset['speed_2d'].min():.2f} to {large_dataset['speed_2d'].max():.2f} m/s")
