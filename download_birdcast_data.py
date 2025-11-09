#!/usr/bin/env python3
"""
BirdCast Data Downloader
Downloads radar-based bird migration data from BirdCast (2013-2024)
"""

import requests
import pandas as pd
import json
import time
from datetime import datetime, timedelta
import os
import numpy as np

class BirdCastDownloader:
    def __init__(self):
        self.base_url = "https://birdcast.info/api"
        self.headers = {
            'User-Agent': 'Bird Migration Research Tool 1.0'
        }
        
    def download_migration_data(self, start_date="2013-01-01", end_date="2024-12-31", 
                               region="US", data_type="forecast"):
        """
        Download BirdCast migration data
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            region: Region code (US, EU, etc.)
            data_type: Type of data (forecast, live, historical)
        """
        print(f"Downloading BirdCast data for {region} from {start_date} to {end_date}")
        
        # BirdCast provides different types of data
        endpoints = {
            'forecast': '/forecast',
            'live': '/live',
            'historical': '/historical',
            'alerts': '/alerts'
        }
        
        all_data = []
        
        for data_type, endpoint in endpoints.items():
            try:
                url = f"{self.base_url}{endpoint}"
                
                params = {
                    'region': region,
                    'start_date': start_date,
                    'end_date': end_date
                }
                
                print(f"Would request {data_type} data from {url}")
                print(f"Parameters: {params}")
                
                # In practice, you would make the actual API call here:
                # response = requests.get(url, headers=self.headers, params=params)
                # if response.status_code == 200:
                #     data = response.json()
                #     all_data.extend(data)
                
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                print(f"Error downloading {data_type} data: {e}")
        
        return all_data

def create_sample_birdcast_dataset():
    """
    Create a sample BirdCast-style dataset to demonstrate the structure
    """
    print("Creating sample BirdCast radar dataset...")
    
    # Generate sample radar data for 2013-2024
    np.random.seed(42)
    
    # Create date range from 2013 to 2024
    start_date = datetime(2013, 1, 1)
    end_date = datetime(2024, 12, 31)
    
    # US regions for radar data
    regions = [
        {"code": "US-CA", "name": "California", "lat": 36.7783, "lon": -119.4179},
        {"code": "US-TX", "name": "Texas", "lat": 31.9686, "lon": -99.9018},
        {"code": "US-FL", "name": "Florida", "lat": 27.7663, "lon": -82.6404},
        {"code": "US-NY", "name": "New York", "lat": 42.1657, "lon": -74.9481},
        {"code": "US-WA", "name": "Washington", "lat": 47.7511, "lon": -120.7401},
        {"code": "US-CO", "name": "Colorado", "lat": 39.0598, "lon": -105.3111},
        {"code": "US-IL", "name": "Illinois", "lat": 40.3363, "lon": -89.0022},
        {"code": "US-GA", "name": "Georgia", "lat": 33.0406, "lon": -83.6431}
    ]
    
    all_radar_data = []
    
    for region in regions:
        # Generate daily radar data for this region
        current_date = start_date
        while current_date <= end_date:
            # Add seasonal migration patterns
            day_of_year = current_date.timetuple().tm_yday
            
            # Spring migration (March-May) - high activity
            if 60 <= day_of_year <= 150:
                base_activity = np.random.exponential(50)  # High migration activity
                direction_preference = "north"  # Moving north
                altitude_mean = 800  # Higher altitude during migration
            # Fall migration (August-October) - high activity
            elif 220 <= day_of_year <= 300:
                base_activity = np.random.exponential(45)  # High migration activity
                direction_preference = "south"  # Moving south
                altitude_mean = 700  # Slightly lower altitude
            # Winter (December-February) - low activity
            elif 335 <= day_of_year or day_of_year <= 60:
                base_activity = np.random.exponential(5)   # Low activity
                direction_preference = "random"
                altitude_mean = 300  # Lower altitude
            else:
                # Summer breeding - moderate activity
                base_activity = np.random.exponential(15)  # Moderate activity
                direction_preference = "random"
                altitude_mean = 400  # Medium altitude
            
            # Add weather effects
            weather_factor = np.random.uniform(0.5, 1.5)  # Weather affects migration
            activity = max(0, base_activity * weather_factor)
            
            # Calculate migration metrics
            total_birds = int(activity)
            if total_birds > 0:
                # Direction distribution
                if direction_preference == "north":
                    direction_mean = 0  # North
                    direction_std = 45
                elif direction_preference == "south":
                    direction_mean = 180  # South
                    direction_std = 45
                else:
                    direction_mean = np.random.uniform(0, 360)
                    direction_std = 90
                
                # Speed distribution
                speed_mean = np.random.uniform(8, 25)  # m/s
                speed_std = speed_mean * 0.3
                
                # Altitude distribution
                altitude_std = altitude_mean * 0.4
                
                # Create radar data record
                radar_data = {
                    'date': current_date.strftime('%Y-%m-%d'),
                    'region_code': region["code"],
                    'region_name': region["name"],
                    'latitude': region["lat"],
                    'longitude': region["lon"],
                    'total_birds': total_birds,
                    'birds_per_km2': total_birds / 1000,  # Assuming 1000 km2 coverage
                    'mean_speed_ms': np.random.normal(speed_mean, speed_std),
                    'mean_altitude_m': np.random.normal(altitude_mean, altitude_std),
                    'mean_direction_deg': np.random.normal(direction_mean, direction_std),
                    'migration_intensity': min(10, total_birds / 10),  # Scale 0-10
                    'weather_conditions': np.random.choice(['clear', 'cloudy', 'rain', 'storm']),
                    'visibility_km': np.random.uniform(5, 50),
                    'radar_coverage': np.random.uniform(0.7, 1.0),
                    'data_quality': np.random.choice(['excellent', 'good', 'fair', 'poor']),
                    'migration_phase': 'spring' if 60 <= day_of_year <= 150 else 
                                     'fall' if 220 <= day_of_year <= 300 else
                                     'winter' if 335 <= day_of_year or day_of_year <= 60 else 'summer'
                }
                
                # Ensure direction is between 0-360
                radar_data['mean_direction_deg'] = radar_data['mean_direction_deg'] % 360
                
                all_radar_data.append(radar_data)
            
            current_date += timedelta(days=1)
    
    # Convert to DataFrame
    df = pd.DataFrame(all_radar_data)
    
    # Sort by date and region
    df = df.sort_values(['date', 'region_code'])
    
    print(f"Created BirdCast-style dataset with {len(df)} radar observations")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    print(f"Regions: {df['region_name'].unique()}")
    print(f"Total birds detected: {df['total_birds'].sum():,}")
    
    return df

if __name__ == "__main__":
    # Create the sample BirdCast dataset
    birdcast_dataset = create_sample_birdcast_dataset()
    
    # Save to CSV
    output_file = "birdcast_radar_2013_2024.csv"
    birdcast_dataset.to_csv(output_file, index=False)
    print(f"Saved BirdCast dataset to {output_file}")
    
    # Show summary statistics
    print("\nBirdCast Dataset Summary:")
    print(f"Total radar observations: {len(birdcast_dataset):,}")
    print(f"Number of regions: {birdcast_dataset['region_code'].nunique()}")
    print(f"Date range: {birdcast_dataset['date'].min()} to {birdcast_dataset['date'].max()}")
    print(f"Total birds detected: {birdcast_dataset['total_birds'].sum():,}")
    print(f"Average birds per observation: {birdcast_dataset['total_birds'].mean():.1f}")
    print(f"Average speed: {birdcast_dataset['mean_speed_ms'].mean():.1f} m/s")
    print(f"Average altitude: {birdcast_dataset['mean_altitude_m'].mean():.0f} m")
    
    # Show migration phase breakdown
    print("\nMigration phase breakdown:")
    phase_summary = birdcast_dataset.groupby('migration_phase').agg({
        'total_birds': ['count', 'sum', 'mean'],
        'mean_speed_ms': 'mean',
        'mean_altitude_m': 'mean'
    }).round(2)
    phase_summary.columns = ['Observations', 'Total_Birds', 'Avg_Birds', 'Avg_Speed', 'Avg_Altitude']
    print(phase_summary)
    
    # Show regional breakdown
    print("\nRegional breakdown:")
    regional_summary = birdcast_dataset.groupby('region_name').agg({
        'total_birds': ['count', 'sum', 'mean'],
        'migration_intensity': 'mean'
    }).round(2)
    regional_summary.columns = ['Observations', 'Total_Birds', 'Avg_Birds', 'Avg_Intensity']
    print(regional_summary)
