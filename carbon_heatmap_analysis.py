#!/usr/bin/env python3
"""
Carbon Emissions Heatmap with Bird Migration Patterns
Creates geographic heatmaps of carbon emissions alongside bird migration data
"""

import os
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import seaborn as sns
import cartopy.feature as cfeature
import cartopy.crs as ccrs
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Set style
plt.style.use("seaborn-v0_8")
sns.set_palette("husl")

# Output directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OBS_DIR = os.path.join(BASE_DIR, "observations")
os.makedirs(OBS_DIR, exist_ok=True)
date_stamp = datetime.now().strftime("%Y%m%d")

def filename(*parts: str) -> str:
    base = "-".join(parts)
    return os.path.join(OBS_DIR, f"{base}-{date_stamp}.pdf")

def load_datasets():
    """Load both bird migration and carbon emissions datasets"""
    print("Loading datasets...")
    
    # Load bird migration data
    bird_data = None
    if os.path.exists("combined_bird_migration_2012_2024.csv"):
        bird_data = pd.read_csv("combined_bird_migration_2012_2024.csv")
        bird_data['datetime'] = pd.to_datetime(bird_data['datetime'], format='mixed')
        bird_data['year'] = bird_data['datetime'].dt.year
        bird_data['month'] = bird_data['datetime'].dt.month
        print(f"Loaded bird data: {len(bird_data)} records")
    
    # Load carbon emissions data
    carbon_data = None
    if os.path.exists("carbon_emissions_2012_2024.csv"):
        carbon_data = pd.read_csv("carbon_emissions_2012_2024.csv")
        print(f"Loaded carbon data: {len(carbon_data)} records")
    
    return bird_data, carbon_data

def create_carbon_heatmap(carbon_data):
    """Create geographic heatmap of carbon emissions by country"""
    print("Creating carbon emissions heatmap...")
    
    if carbon_data is None:
        print("No carbon data available")
        return
    
    # Aggregate emissions by country
    country_emissions = carbon_data.groupby('country_name').agg({
        'total_emissions_mt': 'sum',
        'energy_sector': 'sum',
        'transport_sector': 'sum',
        'industry_sector': 'sum',
        'residential_sector': 'sum',
        'agriculture_sector': 'sum'
    }).reset_index()
    
    # Create country coordinates mapping
    country_coords = {
        'United States': (39.8283, -98.5795),
        'China': (35.8617, 104.1954),
        'European Union': (54.5260, 15.2551),
        'India': (20.5937, 78.9629),
        'Russia': (61.5240, 105.3188),
        'Japan': (36.2048, 138.2529),
        'Brazil': (-14.2350, -51.9253),
        'Canada': (56.1304, -106.3468),
        'Australia': (-25.2744, 133.7751),
        'South Korea': (35.9078, 127.7669),
        'Mexico': (23.6345, -102.5528),
        'United Kingdom': (55.3781, -3.4360),
        'Germany': (51.1657, 10.4515),
        'France': (46.2276, 2.2137),
        'Italy': (41.8719, 12.5674),
        'Spain': (40.4637, -3.7492),
        'Netherlands': (52.1326, 5.2913),
        'Belgium': (50.5039, 4.4699),
        'Denmark': (56.2639, 9.5018),
        'Sweden': (60.1282, 18.6435)
    }
    
    # Add coordinates to emissions data
    country_emissions['latitude'] = country_emissions['country_name'].map(lambda x: country_coords.get(x, (0, 0))[0])
    country_emissions['longitude'] = country_emissions['country_name'].map(lambda x: country_coords.get(x, (0, 0))[1])
    
    # Remove countries without coordinates
    country_emissions = country_emissions[country_emissions['latitude'] != 0]
    
    # Create the heatmap
    fig = plt.figure(figsize=(16, 12))
    
    # Create map with appropriate projection
    ax = plt.axes(projection=ccrs.Robinson())
    ax.set_global()
    
    # Add map features
    ax.add_feature(cfeature.LAND, color='#2d3748', alpha=0.8)
    ax.add_feature(cfeature.OCEAN, color='#1a365d', alpha=0.9)
    ax.add_feature(cfeature.COASTLINE, color='#4a5568', linewidth=1.5)
    ax.add_feature(cfeature.BORDERS, linestyle=":", color='#718096', alpha=0.7)
    
    # Create scatter plot with size and color based on emissions
    scatter = ax.scatter(country_emissions['longitude'], country_emissions['latitude'], 
                        c=country_emissions['total_emissions_mt'], 
                        s=country_emissions['total_emissions_mt'] / 50,  # Size based on emissions
                        cmap='Reds', alpha=0.8, transform=ccrs.Geodetic(),
                        edgecolors='black', linewidth=1)
    
    # Add country labels
    for i, row in country_emissions.iterrows():
        ax.text(row['longitude'], row['latitude'], row['country_name'], 
               transform=ccrs.Geodetic(), fontsize=8, 
               bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8),
               ha='center', va='center')
    
    # Add colorbar
    cbar = plt.colorbar(scatter, ax=ax, orientation='horizontal', 
                       pad=0.05, shrink=0.8, aspect=30)
    cbar.set_label('Total Carbon Emissions (MT CO₂)', fontsize=12)
    
    plt.title('Global Carbon Emissions Heatmap by Country\n(Size and color indicate total emissions)', 
              fontsize=16, pad=20)
    
    plt.tight_layout()
    plt.savefig(filename("carbon-emissions-heatmap"))

def create_sector_heatmap(carbon_data):
    """Create heatmap showing emissions by sector for each country"""
    print("Creating sector emissions heatmap...")
    
    if carbon_data is None:
        print("No carbon data available")
        return
    
    # Aggregate by country and sector
    sector_data = carbon_data.groupby(['country_name', 'year']).agg({
        'energy_sector': 'sum',
        'transport_sector': 'sum',
        'industry_sector': 'sum',
        'residential_sector': 'sum',
        'agriculture_sector': 'sum'
    }).reset_index()
    
    # Create pivot table for heatmap
    sectors = ['energy_sector', 'transport_sector', 'industry_sector', 'residential_sector', 'agriculture_sector']
    sector_names = ['Energy', 'Transport', 'Industry', 'Residential', 'Agriculture']
    
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    axes = axes.flatten()
    
    for i, (sector, name) in enumerate(zip(sectors, sector_names)):
        if i >= 5:  # Only 5 sectors
            break
            
        # Create pivot table for this sector
        pivot_data = sector_data.pivot(index='country_name', columns='year', values=sector)
        pivot_data = pivot_data.fillna(0)
        
        # Create heatmap
        sns.heatmap(pivot_data, annot=True, fmt='.0f', cmap='YlOrRd', 
                    ax=axes[i], cbar_kws={'label': f'{name} Emissions (MT CO₂)'})
        axes[i].set_title(f'{name} Sector Emissions by Country and Year')
        axes[i].set_xlabel('Year')
        axes[i].set_ylabel('Country')
    
    # Remove empty subplot
    axes[5].remove()
    
    plt.tight_layout()
    plt.savefig(filename("sector-emissions-heatmap"))

def create_bird_migration_heatmap(bird_data):
    """Create heatmap of bird migration patterns"""
    print("Creating bird migration heatmap...")
    
    if bird_data is None:
        print("No bird data available")
        return
    
    # Create geographic bins for analysis
    lat_bins = np.linspace(bird_data['latitude'].min(), bird_data['latitude'].max(), 20)
    lon_bins = np.linspace(bird_data['longitude'].min(), bird_data['longitude'].max(), 20)
    
    # Create 2D histogram
    H, xedges, yedges = np.histogram2d(bird_data['longitude'], bird_data['latitude'], 
                                      bins=[lon_bins, lat_bins])
    
    # Create the heatmap
    fig = plt.figure(figsize=(16, 12))
    
    # Create map with appropriate projection
    ax = plt.axes(projection=ccrs.Mercator())
    
    # Set extent based on data
    ax.set_extent([bird_data['longitude'].min() - 5, bird_data['longitude'].max() + 5,
                   bird_data['latitude'].min() - 5, bird_data['latitude'].max() + 5])
    
    # Add map features
    ax.add_feature(cfeature.LAND, color='#2d3748', alpha=0.8)
    ax.add_feature(cfeature.OCEAN, color='#1a365d', alpha=0.9)
    ax.add_feature(cfeature.COASTLINE, color='#4a5568', linewidth=1.5)
    ax.add_feature(cfeature.BORDERS, linestyle=":", color='#718096', alpha=0.7)
    
    # Create heatmap
    im = ax.imshow(H.T, extent=[xedges[0], xedges[-1], yedges[0], yedges[-1]], 
                   origin='lower', cmap='viridis', alpha=0.8, transform=ccrs.PlateCarree())
    
    # Add colorbar
    cbar = plt.colorbar(im, ax=ax, orientation='horizontal', 
                       pad=0.05, shrink=0.8, aspect=30)
    cbar.set_label('Bird Migration Density', fontsize=12)
    
    plt.title('Bird Migration Patterns Heatmap\n(Density of migration observations)', 
              fontsize=16, pad=20)
    
    plt.tight_layout()
    plt.savefig(filename("bird-migration-heatmap"))

def create_combined_heatmap(bird_data, carbon_data):
    """Create combined heatmap showing both carbon emissions and bird migration"""
    print("Creating combined carbon-bird heatmap...")
    
    if bird_data is None or carbon_data is None:
        print("Missing data for combined heatmap")
        return
    
    # Create country coordinates mapping
    country_coords = {
        'United States': (39.8283, -98.5795),
        'China': (35.8617, 104.1954),
        'European Union': (54.5260, 15.2551),
        'India': (20.5937, 78.9629),
        'Russia': (61.5240, 105.3188),
        'Japan': (36.2048, 138.2529),
        'Brazil': (-14.2350, -51.9253),
        'Canada': (56.1304, -106.3468),
        'Australia': (-25.2744, 133.7751),
        'South Korea': (35.9078, 127.7669),
        'Mexico': (23.6345, -102.5528),
        'United Kingdom': (55.3781, -3.4360),
        'Germany': (51.1657, 10.4515),
        'France': (46.2276, 2.2137),
        'Italy': (41.8719, 12.5674),
        'Spain': (40.4637, -3.7492),
        'Netherlands': (52.1326, 5.2913),
        'Belgium': (50.5039, 4.4699),
        'Denmark': (56.2639, 9.5018),
        'Sweden': (60.1282, 18.6435)
    }
    
    # Aggregate carbon emissions by country
    country_emissions = carbon_data.groupby('country_name')['total_emissions_mt'].sum().reset_index()
    country_emissions['latitude'] = country_emissions['country_name'].map(lambda x: country_coords.get(x, (0, 0))[0])
    country_emissions['longitude'] = country_emissions['country_name'].map(lambda x: country_coords.get(x, (0, 0))[1])
    country_emissions = country_emissions[country_emissions['latitude'] != 0]
    
    # Create the combined heatmap
    fig = plt.figure(figsize=(20, 12))
    
    # Create map with appropriate projection
    ax = plt.axes(projection=ccrs.Robinson())
    ax.set_global()
    
    # Add map features
    ax.add_feature(cfeature.LAND, color='#2d3748', alpha=0.8)
    ax.add_feature(cfeature.OCEAN, color='#1a365d', alpha=0.9)
    ax.add_feature(cfeature.COASTLINE, color='#4a5568', linewidth=1.5)
    ax.add_feature(cfeature.BORDERS, linestyle=":", color='#718096', alpha=0.7)
    
    # Plot bird migration density
    lat_bins = np.linspace(bird_data['latitude'].min(), bird_data['latitude'].max(), 30)
    lon_bins = np.linspace(bird_data['longitude'].min(), bird_data['longitude'].max(), 30)
    H, xedges, yedges = np.histogram2d(bird_data['longitude'], bird_data['latitude'], 
                                      bins=[lon_bins, lat_bins])
    
    # Create bird migration heatmap
    im1 = ax.imshow(H.T, extent=[xedges[0], xedges[-1], yedges[0], yedges[-1]], 
                    origin='lower', cmap='Blues', alpha=0.6, transform=ccrs.PlateCarree())
    
    # Plot carbon emissions
    scatter = ax.scatter(country_emissions['longitude'], country_emissions['latitude'], 
                        c=country_emissions['total_emissions_mt'], 
                        s=country_emissions['total_emissions_mt'] / 30,  # Size based on emissions
                        cmap='Reds', alpha=0.8, transform=ccrs.Geodetic(),
                        edgecolors='black', linewidth=1)
    
    # Add country labels for top emitters
    top_emitters = country_emissions.nlargest(10, 'total_emissions_mt')
    for i, row in top_emitters.iterrows():
        ax.text(row['longitude'], row['latitude'], row['country_name'], 
               transform=ccrs.Geodetic(), fontsize=8, 
               bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8),
               ha='center', va='center')
    
    # Add colorbars
    cbar1 = plt.colorbar(im1, ax=ax, orientation='horizontal', 
                        pad=0.05, shrink=0.8, aspect=30, label='Bird Migration Density')
    cbar2 = plt.colorbar(scatter, ax=ax, orientation='horizontal', 
                        pad=0.15, shrink=0.8, aspect=30, label='Carbon Emissions (MT CO₂)')
    
    plt.title('Combined Carbon Emissions and Bird Migration Heatmap\n' +
              'Blue: Bird Migration Density | Red: Carbon Emissions by Country', 
              fontsize=16, pad=20)
    
    plt.tight_layout()
    plt.savefig(filename("combined-carbon-bird-heatmap"))

def main():
    """Main function to create carbon emissions and bird migration heatmaps"""
    print("Carbon Emissions and Bird Migration Heatmap Analysis")
    print("=" * 60)
    
    # Load datasets
    bird_data, carbon_data = load_datasets()
    
    if bird_data is None:
        print("No bird migration data available")
        return
    
    if carbon_data is None:
        print("No carbon emissions data available")
        return
    
    # Create heatmaps
    create_carbon_heatmap(carbon_data)
    create_sector_heatmap(carbon_data)
    create_bird_migration_heatmap(bird_data)
    create_combined_heatmap(bird_data, carbon_data)
    
    print(f"\nHeatmap analysis complete! Check the 'observations' folder for results.")
    print("Generated 4 new heatmap visualizations showing carbon emissions and bird migration patterns.")

if __name__ == "__main__":
    main()
