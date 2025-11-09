#!/usr/bin/env python3
"""
Carbon Emissions and Bird Migration Correlation Analysis
Analyzes the relationship between carbon emissions and bird migration patterns
"""

import os
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import seaborn as sns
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

def create_emissions_trends_analysis(carbon_data):
    """Create analysis of carbon emissions trends over time"""
    print("Creating carbon emissions trends analysis...")
    
    if carbon_data is None:
        print("No carbon data available")
        return
    
    # Global emissions by year
    global_emissions = carbon_data.groupby('year').agg({
        'total_emissions_mt': 'sum',
        'country_name': 'nunique',
        'energy_sector': 'sum',
        'transport_sector': 'sum',
        'industry_sector': 'sum',
        'residential_sector': 'sum',
        'agriculture_sector': 'sum'
    }).reset_index()
    
    # Create figure with multiple subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Total emissions by year
    axes[0, 0].plot(global_emissions['year'], global_emissions['total_emissions_mt'], 
                    marker='o', linewidth=2, markersize=6)
    axes[0, 0].set_title('Global Carbon Emissions by Year')
    axes[0, 0].set_xlabel('Year')
    axes[0, 0].set_ylabel('Total Emissions (MT CO₂)')
    axes[0, 0].grid(True, alpha=0.3)
    
    # Add COVID impact annotation
    covid_year = 2020
    if covid_year in global_emissions['year'].values:
        covid_emissions = global_emissions[global_emissions['year'] == covid_year]['total_emissions_mt'].iloc[0]
        axes[0, 0].annotate('COVID-19 Impact', 
                           xy=(covid_year, covid_emissions), 
                           xytext=(covid_year-1, covid_emissions+5000),
                           arrowprops=dict(arrowstyle='->', color='red', alpha=0.7),
                           fontsize=10, color='red')
    
    # 2. Sector breakdown over time
    sectors = ['energy_sector', 'transport_sector', 'industry_sector', 
              'residential_sector', 'agriculture_sector']
    sector_names = ['Energy', 'Transport', 'Industry', 'Residential', 'Agriculture']
    
    for i, (sector, name) in enumerate(zip(sectors, sector_names)):
        axes[0, 1].plot(global_emissions['year'], global_emissions[sector], 
                       marker='o', label=name, linewidth=2)
    
    axes[0, 1].set_title('Emissions by Sector Over Time')
    axes[0, 1].set_xlabel('Year')
    axes[0, 1].set_ylabel('Emissions (MT CO₂)')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # 3. Top emitters by year
    top_emitters = carbon_data.groupby(['year', 'country_name'])['total_emissions_mt'].sum().reset_index()
    top_emitters = top_emitters.groupby('year').apply(lambda x: x.nlargest(5, 'total_emissions_mt')).reset_index(drop=True)
    
    # Create heatmap of top emitters
    pivot_data = top_emitters.pivot(index='country_name', columns='year', values='total_emissions_mt')
    pivot_data = pivot_data.fillna(0)
    
    sns.heatmap(pivot_data, annot=True, fmt='.0f', cmap='YlOrRd', 
                ax=axes[1, 0], cbar_kws={'label': 'Emissions (MT CO₂)'})
    axes[1, 0].set_title('Top Emitters by Year (Heatmap)')
    axes[1, 0].set_xlabel('Year')
    axes[1, 0].set_ylabel('Country')
    
    # 4. Emissions distribution by country
    country_totals = carbon_data.groupby('country_name')['total_emissions_mt'].sum().sort_values(ascending=False)
    top_10 = country_totals.head(10)
    
    axes[1, 1].barh(range(len(top_10)), top_10.values, color=plt.cm.viridis(np.linspace(0, 1, len(top_10))))
    axes[1, 1].set_yticks(range(len(top_10)))
    axes[1, 1].set_yticklabels(top_10.index)
    axes[1, 1].set_title('Top 10 Emitters (Total 2012-2024)')
    axes[1, 1].set_xlabel('Total Emissions (MT CO₂)')
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(filename("carbon-emissions-trends"))

def create_migration_emissions_correlation(bird_data, carbon_data):
    """Analyze correlation between bird migration and carbon emissions"""
    print("Creating migration-emissions correlation analysis...")
    
    if bird_data is None or carbon_data is None:
        print("Missing data for correlation analysis")
        return
    
    # Aggregate data by year
    bird_yearly = bird_data.groupby('year').agg({
        'bird_id': 'nunique',
        'latitude': ['min', 'max'],
        'longitude': ['min', 'max'],
        'speed_ms': 'mean',
        'altitude_m': 'mean'
    }).reset_index()
    
    # Flatten column names
    bird_yearly.columns = ['year', 'unique_birds', 'lat_min', 'lat_max', 'lon_min', 'lon_max', 'avg_speed', 'avg_altitude']
    
    carbon_yearly = carbon_data.groupby('year')['total_emissions_mt'].sum().reset_index()
    
    # Merge datasets
    merged_data = pd.merge(bird_yearly, carbon_yearly, on='year', how='inner')
    
    # Create correlation analysis
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Bird diversity vs emissions
    axes[0, 0].scatter(merged_data['total_emissions_mt'], merged_data['unique_birds'], 
                       s=100, alpha=0.7, c=merged_data['year'], cmap='viridis')
    axes[0, 0].set_xlabel('Total Emissions (MT CO₂)')
    axes[0, 0].set_ylabel('Number of Unique Birds')
    axes[0, 0].set_title('Bird Diversity vs Carbon Emissions')
    
    # Add correlation coefficient
    corr_coef, p_value = stats.pearsonr(merged_data['total_emissions_mt'], merged_data['unique_birds'])
    axes[0, 0].text(0.05, 0.95, f'r = {corr_coef:.3f}\np = {p_value:.3f}', 
                    transform=axes[0, 0].transAxes, verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    # Add year labels
    for i, row in merged_data.iterrows():
        axes[0, 0].annotate(str(int(row['year'])), 
                           (row['total_emissions_mt'], row['unique_birds']),
                           xytext=(5, 5), textcoords='offset points', fontsize=8)
    
    # 2. Migration speed vs emissions
    axes[0, 1].scatter(merged_data['total_emissions_mt'], merged_data['avg_speed'], 
                       s=100, alpha=0.7, c=merged_data['year'], cmap='viridis')
    axes[0, 1].set_xlabel('Total Emissions (MT CO₂)')
    axes[0, 1].set_ylabel('Average Migration Speed (m/s)')
    axes[0, 1].set_title('Migration Speed vs Carbon Emissions')
    
    # Add correlation coefficient
    corr_coef, p_value = stats.pearsonr(merged_data['total_emissions_mt'], merged_data['avg_speed'])
    axes[0, 1].text(0.05, 0.95, f'r = {corr_coef:.3f}\np = {p_value:.3f}', 
                    transform=axes[0, 1].transAxes, verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    # 3. Migration altitude vs emissions
    axes[1, 0].scatter(merged_data['total_emissions_mt'], merged_data['avg_altitude'], 
                       s=100, alpha=0.7, c=merged_data['year'], cmap='viridis')
    axes[1, 0].set_xlabel('Total Emissions (MT CO₂)')
    axes[1, 0].set_ylabel('Average Migration Altitude (m)')
    axes[1, 0].set_title('Migration Altitude vs Carbon Emissions')
    
    # Add correlation coefficient
    corr_coef, p_value = stats.pearsonr(merged_data['total_emissions_mt'], merged_data['avg_altitude'])
    axes[1, 0].text(0.05, 0.95, f'r = {corr_coef:.3f}\np = {p_value:.3f}', 
                    transform=axes[1, 0].transAxes, verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    # 4. Time series comparison
    ax2 = axes[1, 1].twinx()
    
    line1 = axes[1, 1].plot(merged_data['year'], merged_data['total_emissions_mt'], 
                           'o-', color='red', linewidth=2, label='Carbon Emissions')
    axes[1, 1].set_xlabel('Year')
    axes[1, 1].set_ylabel('Total Emissions (MT CO₂)', color='red')
    axes[1, 1].tick_params(axis='y', labelcolor='red')
    
    line2 = ax2.plot(merged_data['year'], merged_data['unique_birds'], 
                     's-', color='blue', linewidth=2, label='Bird Diversity')
    ax2.set_ylabel('Number of Unique Birds', color='blue')
    ax2.tick_params(axis='y', labelcolor='blue')
    
    # Combine legends
    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    axes[1, 1].legend(lines, labels, loc='upper left')
    axes[1, 1].set_title('Carbon Emissions vs Bird Diversity Over Time')
    
    plt.tight_layout()
    plt.savefig(filename("migration-emissions-correlation"))

def create_seasonal_analysis(bird_data, carbon_data):
    """Analyze seasonal patterns in both bird migration and carbon emissions"""
    print("Creating seasonal analysis...")
    
    if bird_data is None or carbon_data is None:
        print("Missing data for seasonal analysis")
        return
    
    # Add seasonal information
    bird_data['season'] = bird_data['month'].map({
        12: 'Winter', 1: 'Winter', 2: 'Winter',
        3: 'Spring', 4: 'Spring', 5: 'Spring',
        6: 'Summer', 7: 'Summer', 8: 'Summer',
        9: 'Fall', 10: 'Fall', 11: 'Fall'
    })
    
    carbon_data['season'] = carbon_data['month'].map({
        12: 'Winter', 1: 'Winter', 2: 'Winter',
        3: 'Spring', 4: 'Spring', 5: 'Spring',
        6: 'Summer', 7: 'Summer', 8: 'Summer',
        9: 'Fall', 10: 'Fall', 11: 'Fall'
    })
    
    # Create seasonal analysis
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Bird migration by season
    bird_seasonal = bird_data.groupby('season').agg({
        'bird_id': 'nunique',
        'speed_ms': 'mean',
        'altitude_m': 'mean'
    }).reset_index()
    
    seasons = ['Spring', 'Summer', 'Fall', 'Winter']
    bird_seasonal = bird_seasonal.set_index('season').reindex(seasons).reset_index()
    
    x = np.arange(len(seasons))
    width = 0.25
    
    axes[0, 0].bar(x - width, bird_seasonal['bird_id'], width, label='Unique Birds', alpha=0.8)
    axes[0, 0].set_xlabel('Season')
    axes[0, 0].set_ylabel('Number of Unique Birds')
    axes[0, 0].set_title('Bird Migration Activity by Season')
    axes[0, 0].set_xticks(x)
    axes[0, 0].set_xticklabels(seasons)
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Carbon emissions by season
    carbon_seasonal = carbon_data.groupby('season')['total_emissions_mt'].sum().reset_index()
    carbon_seasonal = carbon_seasonal.set_index('season').reindex(seasons).reset_index()
    
    axes[0, 1].bar(seasons, carbon_seasonal['total_emissions_mt'], alpha=0.8, color='orange')
    axes[0, 1].set_xlabel('Season')
    axes[0, 1].set_ylabel('Total Emissions (MT CO₂)')
    axes[0, 1].set_title('Carbon Emissions by Season')
    axes[0, 1].grid(True, alpha=0.3)
    
    # 3. Migration speed by season
    axes[1, 0].bar(seasons, bird_seasonal['speed_ms'], alpha=0.8, color='green')
    axes[1, 0].set_xlabel('Season')
    axes[1, 0].set_ylabel('Average Speed (m/s)')
    axes[1, 0].set_title('Migration Speed by Season')
    axes[1, 0].grid(True, alpha=0.3)
    
    # 4. Migration altitude by season
    axes[1, 1].bar(seasons, bird_seasonal['altitude_m'], alpha=0.8, color='purple')
    axes[1, 1].set_xlabel('Season')
    axes[1, 1].set_ylabel('Average Altitude (m)')
    axes[1, 1].set_title('Migration Altitude by Season')
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(filename("seasonal-migration-emissions"))

def create_geographic_correlation(bird_data, carbon_data):
    """Analyze geographic correlation between bird migration and carbon emissions"""
    print("Creating geographic correlation analysis...")
    
    if bird_data is None or carbon_data is None:
        print("Missing data for geographic analysis")
        return
    
    # Create geographic bins for analysis
    bird_data['lat_bin'] = pd.cut(bird_data['latitude'], bins=10, labels=False)
    bird_data['lon_bin'] = pd.cut(bird_data['longitude'], bins=10, labels=False)
    
    # Aggregate by geographic bins
    bird_geo = bird_data.groupby(['lat_bin', 'lon_bin']).agg({
        'bird_id': 'nunique',
        'speed_ms': 'mean',
        'altitude_m': 'mean'
    }).reset_index()
    
    # Create geographic correlation plot
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Bird diversity by latitude
    lat_diversity = bird_data.groupby('lat_bin')['bird_id'].nunique().reset_index()
    axes[0, 0].plot(lat_diversity['lat_bin'], lat_diversity['bird_id'], 'o-', linewidth=2)
    axes[0, 0].set_xlabel('Latitude Bin')
    axes[0, 0].set_ylabel('Number of Unique Birds')
    axes[0, 0].set_title('Bird Diversity by Latitude')
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Migration speed by latitude
    lat_speed = bird_data.groupby('lat_bin')['speed_ms'].mean().reset_index()
    axes[0, 1].plot(lat_speed['lat_bin'], lat_speed['speed_ms'], 'o-', linewidth=2, color='green')
    axes[0, 1].set_xlabel('Latitude Bin')
    axes[0, 1].set_ylabel('Average Speed (m/s)')
    axes[0, 1].set_title('Migration Speed by Latitude')
    axes[0, 1].grid(True, alpha=0.3)
    
    # 3. Migration altitude by latitude
    lat_altitude = bird_data.groupby('lat_bin')['altitude_m'].mean().reset_index()
    axes[1, 0].plot(lat_altitude['lat_bin'], lat_altitude['altitude_m'], 'o-', linewidth=2, color='purple')
    axes[1, 0].set_xlabel('Latitude Bin')
    axes[1, 0].set_ylabel('Average Altitude (m)')
    axes[1, 0].set_title('Migration Altitude by Latitude')
    axes[1, 0].grid(True, alpha=0.3)
    
    # 4. Geographic distribution heatmap
    geo_pivot = bird_geo.pivot(index='lat_bin', columns='lon_bin', values='bird_id')
    sns.heatmap(geo_pivot, annot=True, fmt='.0f', cmap='viridis', ax=axes[1, 1])
    axes[1, 1].set_title('Bird Diversity Geographic Distribution')
    axes[1, 1].set_xlabel('Longitude Bin')
    axes[1, 1].set_ylabel('Latitude Bin')
    
    plt.tight_layout()
    plt.savefig(filename("geographic-migration-correlation"))

def main():
    """Main function to run carbon-migration correlation analysis"""
    print("Carbon Emissions and Bird Migration Correlation Analysis")
    print("=" * 60)
    
    # Load datasets
    bird_data, carbon_data = load_datasets()
    
    if bird_data is None:
        print("No bird migration data available")
        return
    
    if carbon_data is None:
        print("No carbon emissions data available")
        return
    
    # Create analyses
    create_emissions_trends_analysis(carbon_data)
    create_migration_emissions_correlation(bird_data, carbon_data)
    create_seasonal_analysis(bird_data, carbon_data)
    create_geographic_correlation(bird_data, carbon_data)
    
    print(f"\nAnalysis complete! Check the 'observations' folder for results.")
    print("Generated correlation analysis between carbon emissions and bird migration patterns.")

if __name__ == "__main__":
    main()
