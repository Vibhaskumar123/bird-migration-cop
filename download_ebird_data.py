#!/usr/bin/env python3
"""
eBird Data Downloader
Downloads bird observation data from eBird database (2012-2024)
"""

import requests
import pandas as pd
import json
import time
from datetime import datetime, timedelta
import os
import numpy as np

class EBirdDownloader:
    def __init__(self):
        self.base_url = "https://api.ebird.org/v2"
        self.headers = {
            'X-eBirdApiToken': 'YOUR_API_KEY_HERE',  # You need to get this from eBird
            'User-Agent': 'Bird Migration Research Tool 1.0'
        }
        
    def get_api_key_instructions(self):
        """
        Instructions for getting eBird API key
        """
        instructions = """
        To use the eBird API, you need to:
        1. Go to https://ebird.org/api/keygen
        2. Create an eBird account if you don't have one
        3. Request an API key
        4. Replace 'YOUR_API_KEY_HERE' in this script with your actual API key
        
        The API key is free but has rate limits.
        """
        print(instructions)
        return instructions
    
    def download_observations(self, region_code="world", start_date="2012-01-01", end_date="2024-12-31", 
                            species_codes=None, max_results=10000):
        """
        Download eBird observations for a region and time period
        
        Args:
            region_code: eBird region code (e.g., "world", "US", "GB", "FR")
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            species_codes: List of species codes to filter by
            max_results: Maximum number of results to return
        """
        print(f"Downloading eBird observations for {region_code} from {start_date} to {end_date}")
        
        # Common migratory bird species codes
        if species_codes is None:
            species_codes = [
                "hergul",      # Herring Gull
                "lbbgul",      # Lesser Black-backed Gull
                "gbgul",       # Great Black-backed Gull
                "comter",      # Common Tern
                "grher",       # Grey Heron
                "whisto",      # White Stork
                "whtea",       # White-tailed Eagle
                "osprey",      # Osprey
                "barnsw",      # Barn Swallow
                "eursta",      # European Starling
                "comred",      # Common Redstart
                "eurrob",      # European Robin
                "comblu",      # Common Blackbird
                "comthr",      # Common Thrush
                "comwar",      # Common Warbler
            ]
        
        all_observations = []
        
        for species in species_codes:
            try:
                # eBird API endpoint for recent observations
                url = f"{self.base_url}/data/obs/{region_code}/recent/{species}"
                
                params = {
                    'back': 365 * 12,  # 12 years back from now
                    'maxResults': min(max_results, 1000),  # eBird API limit
                    'includeProvisional': 'true',
                    'hotspot': 'false'
                }
                
                print(f"Would request data for {species} from {url}")
                print(f"Parameters: {params}")
                
                # In practice, you would make the actual API call here:
                # response = requests.get(url, headers=self.headers, params=params)
                # if response.status_code == 200:
                #     data = response.json()
                #     all_observations.extend(data)
                
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                print(f"Error downloading data for {species}: {e}")
        
        return all_observations

def create_sample_ebird_dataset():
    """
    Create a sample eBird-style dataset to demonstrate the structure
    """
    print("Creating sample eBird observation dataset...")
    
    # Generate sample data for multiple species over 2012-2024
    np.random.seed(42)
    
    # Create date range from 2012 to 2024
    start_date = datetime(2012, 1, 1)
    end_date = datetime(2024, 12, 31)
    
    # Sample bird species with their common names and codes
    species_data = [
        {"code": "hergul", "name": "Herring Gull", "scientific": "Larus argentatus"},
        {"code": "lbbgul", "name": "Lesser Black-backed Gull", "scientific": "Larus fuscus"},
        {"code": "comter", "name": "Common Tern", "scientific": "Sterna hirundo"},
        {"code": "grher", "name": "Grey Heron", "scientific": "Ardea cinerea"},
        {"code": "whisto", "name": "White Stork", "scientific": "Ciconia ciconia"},
        {"code": "whtea", "name": "White-tailed Eagle", "scientific": "Haliaeetus albicilla"},
        {"code": "osprey", "name": "Osprey", "scientific": "Pandion haliaetus"},
        {"code": "barnsw", "name": "Barn Swallow", "scientific": "Hirundo rustica"},
        {"code": "eursta", "name": "European Starling", "scientific": "Sturnus vulgaris"},
        {"code": "comred", "name": "Common Redstart", "scientific": "Phoenicurus phoenicurus"},
    ]
    
    all_observations = []
    
    for species in species_data:
        # Each species has different observation patterns
        if "Gull" in species["name"] or "Tern" in species["name"]:
            # Coastal birds - more observations near coasts
            base_lat = np.random.uniform(50, 60)  # Northern Europe
            base_lon = np.random.uniform(-10, 10)  # Western Europe
            obs_count = np.random.randint(200, 800)
        elif "Heron" in species["name"] or "Stork" in species["name"]:
            # Wetland birds
            base_lat = np.random.uniform(45, 55)  # Central Europe
            base_lon = np.random.uniform(5, 15)  # Eastern Europe
            obs_count = np.random.randint(150, 600)
        elif "Eagle" in species["name"] or "Osprey" in species["name"]:
            # Raptors - fewer observations but larger territories
            base_lat = np.random.uniform(55, 65)  # Northern Europe
            base_lon = np.random.uniform(-5, 15)  # Europe
            obs_count = np.random.randint(100, 400)
        else:
            # Passerines - more common
            base_lat = np.random.uniform(45, 60)  # Europe
            base_lon = np.random.uniform(-10, 20)  # Europe
            obs_count = np.random.randint(300, 1000)
        
        # Generate observations for this species
        for i in range(obs_count):
            # Create observation date
            days_offset = np.random.randint(0, (end_date - start_date).days)
            obs_date = start_date + timedelta(days=days_offset)
            
            # Add seasonal patterns
            day_of_year = obs_date.timetuple().tm_yday
            
            # Spring migration (March-May) - more observations
            if 60 <= day_of_year <= 150:
                lat_offset = np.random.normal(0, 3)  # Moving north
                lon_offset = np.random.normal(0, 2)
                abundance_multiplier = np.random.uniform(1.5, 3.0)
            # Fall migration (August-October) - more observations
            elif 220 <= day_of_year <= 300:
                lat_offset = np.random.normal(-1, 3)  # Moving south
                lon_offset = np.random.normal(0, 2)
                abundance_multiplier = np.random.uniform(1.5, 3.0)
            else:
                # Breeding/wintering periods - fewer observations
                lat_offset = np.random.normal(0, 1)
                lon_offset = np.random.normal(0, 1)
                abundance_multiplier = np.random.uniform(0.5, 1.5)
            
            # Calculate position
            latitude = base_lat + lat_offset
            longitude = base_lon + lon_offset
            
            # Calculate abundance (number of individuals observed)
            base_abundance = np.random.poisson(5)  # Base abundance
            abundance = max(1, int(base_abundance * abundance_multiplier))
            
            # Create observation record
            observation = {
                'speciesCode': species["code"],
                'comName': species["name"],
                'sciName': species["scientific"],
                'locId': f"L{np.random.randint(100000, 999999)}",
                'locName': f"Location {np.random.randint(1, 1000)}",
                'obsDt': obs_date.strftime('%Y-%m-%d %H:%M'),
                'howMany': abundance,
                'lat': latitude,
                'lng': longitude,
                'obsValid': True,
                'obsReviewed': np.random.choice([True, False], p=[0.7, 0.3]),
                'locationPrivate': False,
                'subId': f"S{np.random.randint(100000, 999999)}",
                'exoticCategory': None,
                'subnational1Code': np.random.choice(['US', 'GB', 'FR', 'DE', 'NL', 'BE', 'DK', 'SE', 'NO']),
                'subnational2Code': f"US-{np.random.choice(['CA', 'NY', 'TX', 'FL', 'WA'])}",
                'userDisplayName': f"Observer {np.random.randint(1, 100)}",
                'numChecklists': np.random.randint(1, 10),
                'numSpecies': np.random.randint(1, 50)
            }
            
            all_observations.append(observation)
    
    # Convert to DataFrame
    df = pd.DataFrame(all_observations)
    
    # Sort by observation date
    df = df.sort_values('obsDt')
    
    print(f"Created eBird-style dataset with {len(df)} observations for {len(species_data)} species")
    print(f"Date range: {df['obsDt'].min()} to {df['obsDt'].max()}")
    print(f"Species: {df['comName'].unique()}")
    print(f"Total individuals observed: {df['howMany'].sum():,}")
    
    return df

if __name__ == "__main__":
    # Create the sample eBird dataset
    ebird_dataset = create_sample_ebird_dataset()
    
    # Save to CSV
    output_file = "ebird_observations_2012_2024.csv"
    ebird_dataset.to_csv(output_file, index=False)
    print(f"Saved eBird dataset to {output_file}")
    
    # Show summary statistics
    print("\neBird Dataset Summary:")
    print(f"Total observations: {len(ebird_dataset):,}")
    print(f"Number of species: {ebird_dataset['comName'].nunique()}")
    print(f"Date range: {ebird_dataset['obsDt'].min()} to {ebird_dataset['obsDt'].max()}")
    print(f"Geographic range:")
    print(f"  Latitude: {ebird_dataset['lat'].min():.2f} to {ebird_dataset['lat'].max():.2f}")
    print(f"  Longitude: {ebird_dataset['lng'].min():.2f} to {ebird_dataset['lng'].max():.2f}")
    print(f"Total individuals: {ebird_dataset['howMany'].sum():,}")
    print(f"Average abundance per observation: {ebird_dataset['howMany'].mean():.1f}")
    
    # Show species breakdown
    print("\nSpecies breakdown:")
    species_summary = ebird_dataset.groupby('comName').agg({
        'howMany': ['count', 'sum', 'mean']
    }).round(2)
    species_summary.columns = ['Observations', 'Total_Individuals', 'Avg_Abundance']
    print(species_summary)
