#!/usr/bin/env python3
"""
Enhanced Bird Migration Tracker
Updated version to handle large datasets (2012-2024) with improved visualizations
"""

import os
import matplotlib.pyplot as plt
import cartopy.feature as cfeature
import cartopy.crs as ccrs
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

# Output directory and filename helpers
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OBS_DIR = os.path.join(BASE_DIR, "observations")
os.makedirs(OBS_DIR, exist_ok=True)
date_stamp = datetime.now().strftime("%Y%m%d")

def filename(*parts: str) -> str:
    base = "-".join(parts)
    return os.path.join(OBS_DIR, f"{base}-{date_stamp}.pdf")

def load_large_dataset():
    """
    Load the large combined dataset, or create sample data if not available
    """
    if os.path.exists("combined_bird_migration_2012_2024.csv"):
        print("Loading combined large dataset...")
        data = pd.read_csv("combined_bird_migration_2012_2024.csv")
        data['datetime'] = pd.to_datetime(data['datetime'], format='mixed')
    elif os.path.exists("large_bird_tracking_2012_2024.csv"):
        print("Loading large Movebank-style dataset...")
        data = pd.read_csv("large_bird_tracking_2012_2024.csv")
        data['datetime'] = pd.to_datetime(data['date_time'])
        data['bird_id'] = data['bird_name']
        data['speed_ms'] = data['speed_2d']
        data['altitude_m'] = data['altitude']
        data['direction_deg'] = data['direction']
        data['abundance'] = 1
        data['data_source'] = 'movebank'
    else:
        print("Large dataset not found. Using original small dataset...")
        data = pd.read_csv("bird_tracking.csv")
        data['datetime'] = pd.to_datetime(data['date_time'])
        data['bird_id'] = data['bird_name']
        data['speed_ms'] = data['speed_2d']
        data['altitude_m'] = data['altitude']
        data['direction_deg'] = data['direction']
        data['abundance'] = 1
        data['data_source'] = 'original'
    
    print(f"Loaded dataset with {len(data):,} records")
    print(f"Date range: {data['datetime'].min()} to {data['datetime'].max()}")
    print(f"Unique birds: {data['bird_id'].nunique()}")
    
    return data

def create_enhanced_trajectory_plot(data):
    """
    Create enhanced trajectory plot with time-based coloring and multiple data sources
    """
    print("Creating enhanced trajectory plot...")
    
    plt.figure(figsize=(15, 12))
    
    # Create subplot for different data sources
    sources = data['data_source'].unique() if 'data_source' in data.columns else ['original']
    
    for i, source in enumerate(sources):
        plt.subplot(2, 2, i+1)
        
        source_data = data[data['data_source'] == source] if 'data_source' in data.columns else data
        
        # Get unique birds for this source
        birds = source_data['bird_id'].unique()
        colors = plt.cm.tab20(np.linspace(0, 1, len(birds)))
        
        for j, (bird, color) in enumerate(zip(birds, colors)):
            bird_data = source_data[source_data['bird_id'] == bird]
            
            if len(bird_data) > 0:
                x, y = bird_data['longitude'], bird_data['latitude']
                
                # Plot trajectory with time-based coloring
                if 'datetime' in bird_data.columns:
                    times = bird_data['datetime']
                    time_numeric = pd.to_numeric(times)
                    scatter = plt.scatter(x, y, c=time_numeric, cmap='viridis', 
                                        alpha=0.7, s=20, label=bird)
                    
                    # Add start/end markers
                    if len(x) > 0:
                        plt.plot(x.iloc[0], y.iloc[0], 'o', color=color, markersize=8, 
                               markeredgecolor='white', markeredgewidth=2)
                        plt.plot(x.iloc[-1], y.iloc[-1], 's', color=color, markersize=8, 
                               markeredgecolor='white', markeredgewidth=2)
                else:
                    plt.plot(x, y, '.', color=color, alpha=0.7, label=bird)
        
        plt.xlabel("Longitude")
        plt.ylabel("Latitude")
        plt.title(f"Flight Routes - {source.title()}")
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(filename("enhanced-routes"))

def create_speed_analysis(data):
    """
    Create comprehensive speed analysis
    """
    print("Creating speed analysis...")
    
    # Filter data with speed information
    speed_data = data[data['speed_ms'].notna()]
    
    if len(speed_data) == 0:
        print("No speed data available")
        return
    
    # Create figure with multiple subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Speed distribution by bird/species
    birds = speed_data['bird_id'].unique()
    colors = plt.cm.tab20(np.linspace(0, 1, len(birds)))
    
    for bird, color in zip(birds, colors):
        bird_speeds = speed_data[speed_data['bird_id'] == bird]['speed_ms']
        axes[0, 0].hist(bird_speeds, bins=30, alpha=0.7, label=bird, color=color, density=True)
    
    axes[0, 0].set_xlabel("Speed (m/s)")
    axes[0, 0].set_ylabel("Density")
    axes[0, 0].set_title("Speed Distribution by Bird/Species")
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Speed vs time (if datetime available)
    if 'datetime' in speed_data.columns:
        for bird, color in zip(birds, colors):
            bird_data = speed_data[speed_data['bird_id'] == bird]
            if len(bird_data) > 0:
                times = bird_data['datetime']
                speeds = bird_data['speed_ms']
                axes[0, 1].scatter(times, speeds, alpha=0.6, color=color, label=bird, s=20)
        
        axes[0, 1].set_xlabel("Date")
        axes[0, 1].set_ylabel("Speed (m/s)")
        axes[0, 1].set_title("Speed Over Time")
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)
    
    # 3. Speed vs altitude (if altitude available)
    if 'altitude_m' in speed_data.columns:
        altitude_data = speed_data[speed_data['altitude_m'].notna()]
        if len(altitude_data) > 0:
            axes[1, 0].scatter(altitude_data['altitude_m'], altitude_data['speed_ms'], 
                             alpha=0.6, s=20)
            axes[1, 0].set_xlabel("Altitude (m)")
            axes[1, 0].set_ylabel("Speed (m/s)")
            axes[1, 0].set_title("Speed vs Altitude")
            axes[1, 0].grid(True, alpha=0.3)
    
    # 4. Speed statistics
    speed_stats = speed_data.groupby('bird_id')['speed_ms'].agg(['mean', 'std', 'max', 'min']).round(2)
    
    # Create bar plot of mean speeds
    birds_with_data = speed_stats.index
    mean_speeds = speed_stats['mean']
    std_speeds = speed_stats['std']
    
    x_pos = np.arange(len(birds_with_data))
    axes[1, 1].bar(x_pos, mean_speeds, yerr=std_speeds, capsize=5, alpha=0.7)
    axes[1, 1].set_xlabel("Bird/Species")
    axes[1, 1].set_ylabel("Mean Speed (m/s)")
    axes[1, 1].set_title("Mean Speed by Bird/Species")
    axes[1, 1].set_xticks(x_pos)
    axes[1, 1].set_xticklabels(birds_with_data, rotation=45, ha='right')
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(filename("enhanced-speed-analysis"))

def create_temporal_analysis(data):
    """
    Create temporal analysis of migration patterns
    """
    print("Creating temporal analysis...")
    
    if 'datetime' not in data.columns:
        print("No datetime information available")
        return
    
    # Add temporal features
    data['year'] = data['datetime'].dt.year
    data['month'] = data['datetime'].dt.month
    data['day_of_year'] = data['datetime'].dt.dayofyear
    data['hour'] = data['datetime'].dt.hour
    
    # Create figure with multiple subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Observations by year
    yearly_counts = data.groupby('year').size()
    axes[0, 0].bar(yearly_counts.index, yearly_counts.values, alpha=0.7)
    axes[0, 0].set_xlabel("Year")
    axes[0, 0].set_ylabel("Number of Observations")
    axes[0, 0].set_title("Observations by Year")
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Observations by month
    monthly_counts = data.groupby('month').size()
    axes[0, 1].bar(monthly_counts.index, monthly_counts.values, alpha=0.7)
    axes[0, 1].set_xlabel("Month")
    axes[0, 1].set_ylabel("Number of Observations")
    axes[0, 1].set_title("Observations by Month")
    axes[0, 1].set_xticks(range(1, 13))
    axes[0, 1].set_xticklabels(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                               'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
    axes[0, 1].grid(True, alpha=0.3)
    
    # 3. Observations by day of year (seasonal pattern)
    doy_counts = data.groupby('day_of_year').size()
    axes[1, 0].plot(doy_counts.index, doy_counts.values, alpha=0.7, linewidth=2)
    axes[1, 0].set_xlabel("Day of Year")
    axes[1, 0].set_ylabel("Number of Observations")
    axes[1, 0].set_title("Seasonal Pattern of Observations")
    axes[1, 0].grid(True, alpha=0.3)
    
    # Add seasonal markers
    axes[1, 0].axvline(x=60, color='green', linestyle='--', alpha=0.7, label='Spring Start')
    axes[1, 0].axvline(x=150, color='green', linestyle='--', alpha=0.7, label='Spring End')
    axes[1, 0].axvline(x=220, color='orange', linestyle='--', alpha=0.7, label='Fall Start')
    axes[1, 0].axvline(x=300, color='orange', linestyle='--', alpha=0.7, label='Fall End')
    axes[1, 0].legend()
    
    # 4. Observations by hour of day
    hourly_counts = data.groupby('hour').size()
    axes[1, 1].bar(hourly_counts.index, hourly_counts.values, alpha=0.7)
    axes[1, 1].set_xlabel("Hour of Day")
    axes[1, 1].set_ylabel("Number of Observations")
    axes[1, 1].set_title("Observations by Hour of Day")
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(filename("temporal-analysis"))

def create_geographic_analysis(data):
    """
    Create geographic analysis of migration patterns
    """
    print("Creating geographic analysis...")
    
    # Create figure with multiple subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Geographic distribution
    axes[0, 0].scatter(data['longitude'], data['latitude'], alpha=0.6, s=20)
    axes[0, 0].set_xlabel("Longitude")
    axes[0, 0].set_ylabel("Latitude")
    axes[0, 0].set_title("Geographic Distribution of Observations")
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Density plot
    if len(data) > 1000:  # Only for large datasets
        axes[0, 1].hexbin(data['longitude'], data['latitude'], gridsize=20, alpha=0.7)
        axes[0, 1].set_xlabel("Longitude")
        axes[0, 1].set_ylabel("Latitude")
        axes[0, 1].set_title("Observation Density")
    else:
        axes[0, 1].scatter(data['longitude'], data['latitude'], alpha=0.6, s=20)
        axes[0, 1].set_xlabel("Longitude")
        axes[0, 1].set_ylabel("Latitude")
        axes[0, 1].set_title("Geographic Distribution")
    
    # 3. Latitude distribution
    axes[1, 0].hist(data['latitude'], bins=30, alpha=0.7, edgecolor='black')
    axes[1, 0].set_xlabel("Latitude")
    axes[1, 0].set_ylabel("Frequency")
    axes[1, 0].set_title("Latitude Distribution")
    axes[1, 0].grid(True, alpha=0.3)
    
    # 4. Longitude distribution
    axes[1, 1].hist(data['longitude'], bins=30, alpha=0.7, edgecolor='black')
    axes[1, 1].set_xlabel("Longitude")
    axes[1, 1].set_ylabel("Frequency")
    axes[1, 1].set_title("Longitude Distribution")
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(filename("geographic-analysis"))

def create_enhanced_map(data):
    """
    Create enhanced map with multiple data sources and time progression
    """
    print("Creating enhanced migration map...")
    
    try:
        fig = plt.figure(figsize=(16, 12))
        
        # Create map with appropriate projection
        ax = plt.axes(projection=ccrs.Mercator())
        
        # Set extent based on data
        lat_min, lat_max = data['latitude'].min(), data['latitude'].max()
        lon_min, lon_max = data['longitude'].min(), data['longitude'].max()
        
        # Add some padding
        lat_padding = (lat_max - lat_min) * 0.1
        lon_padding = (lon_max - lon_min) * 0.1
        
        ax.set_extent([lon_min - lon_padding, lon_max + lon_padding, 
                       lat_min - lat_padding, lat_max + lat_padding])
        
        # Add map features
        ax.add_feature(cfeature.LAND, color='#2d3748', alpha=0.8)
        ax.add_feature(cfeature.OCEAN, color='#1a365d', alpha=0.9)
        ax.add_feature(cfeature.COASTLINE, color='#4a5568', linewidth=1.5)
        ax.add_feature(cfeature.BORDERS, linestyle=":", color='#718096', alpha=0.7)
        ax.add_feature(cfeature.LAKES, color='#3182ce', alpha=0.6)
        
        # Plot data by source
        sources = data['data_source'].unique() if 'data_source' in data.columns else ['original']
        colors = ['#e53e3e', '#38a169', '#3182ce', '#f59e0b', '#9f7aea']
        
        for i, source in enumerate(sources):
            source_data = data[data['data_source'] == source] if 'data_source' in data.columns else data
            color = colors[i % len(colors)]
            
            # Plot trajectory with time-based coloring
            if 'datetime' in source_data.columns and len(source_data) > 0:
                times = source_data['datetime']
                time_numeric = pd.to_numeric(times)
                
                scatter = ax.scatter(source_data['longitude'], source_data['latitude'], 
                                  c=time_numeric, transform=ccrs.Geodetic(), 
                                  cmap='viridis', alpha=0.7, s=20, 
                                  label=f"{source.title()} ({len(source_data):,} points)")
                
                # Add start/end markers for each bird
                birds = source_data['bird_id'].unique()
                for bird in birds:
                    bird_data = source_data[source_data['bird_id'] == bird]
                    if len(bird_data) > 0:
                        # Start point
                        ax.plot(bird_data['longitude'].iloc[0], bird_data['latitude'].iloc[0], 
                               'o', color=color, markersize=6, transform=ccrs.Geodetic(), 
                               markeredgecolor='white', markeredgewidth=1)
                        # End point
                        ax.plot(bird_data['longitude'].iloc[-1], bird_data['latitude'].iloc[-1], 
                               's', color=color, markersize=6, transform=ccrs.Geodetic(), 
                               markeredgecolor='white', markeredgewidth=1)
            else:
                # Fallback without time coloring
                ax.scatter(source_data['longitude'], source_data['latitude'], 
                         transform=ccrs.Geodetic(), color=color, alpha=0.7, s=20,
                         label=f"{source.title()} ({len(source_data):,} points)")
        
        # Add legend
        plt.legend(loc="upper left", framealpha=0.9)
        
        # Add title with dataset info
        title = f"Enhanced Bird Migration Map\n"
        title += f"Period: {data['datetime'].min().strftime('%Y-%m-%d')} to {data['datetime'].max().strftime('%Y-%m-%d')}\n"
        title += f"Total Observations: {len(data):,} | Unique Birds: {data['bird_id'].nunique()}"
        
        plt.title(title, fontsize=14, pad=20)
        
        # Add colorbar for time progression
        if 'datetime' in data.columns:
            cbar = plt.colorbar(scatter, ax=ax, orientation='horizontal', 
                               pad=0.05, shrink=0.8, aspect=30)
            cbar.set_label('Time Progression', fontsize=12)
        
        plt.tight_layout()
        plt.savefig(filename("enhanced-migration-map"))
        
    except Exception as e:
        print(f"Skipping map generation due to error: {e}")

def create_data_quality_report(data):
    """
    Create a data quality report
    """
    print("Creating data quality report...")
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Data completeness by source
    if 'data_source' in data.columns:
        completeness = data.groupby('data_source').agg({
            'speed_ms': lambda x: x.notna().sum() / len(x) * 100,
            'altitude_m': lambda x: x.notna().sum() / len(x) * 100,
            'direction_deg': lambda x: x.notna().sum() / len(x) * 100
        }).round(1)
        
        completeness.plot(kind='bar', ax=axes[0, 0])
        axes[0, 0].set_title("Data Completeness by Source")
        axes[0, 0].set_ylabel("Completeness (%)")
        axes[0, 0].legend()
        axes[0, 0].tick_params(axis='x', rotation=45)
    
    # 2. Temporal coverage
    if 'datetime' in data.columns:
        yearly_counts = data.groupby(data['datetime'].dt.year).size()
        axes[0, 1].bar(yearly_counts.index, yearly_counts.values, alpha=0.7)
        axes[0, 1].set_title("Temporal Coverage by Year")
        axes[0, 1].set_xlabel("Year")
        axes[0, 1].set_ylabel("Number of Observations")
    
    # 3. Geographic coverage
    axes[1, 0].scatter(data['longitude'], data['latitude'], alpha=0.6, s=20)
    axes[1, 0].set_title("Geographic Coverage")
    axes[1, 0].set_xlabel("Longitude")
    axes[1, 0].set_ylabel("Latitude")
    
    # 4. Data volume by bird/species
    bird_counts = data['bird_id'].value_counts()
    axes[1, 1].bar(range(len(bird_counts)), bird_counts.values, alpha=0.7)
    axes[1, 1].set_title("Data Volume by Bird/Species")
    axes[1, 1].set_xlabel("Bird/Species")
    axes[1, 1].set_ylabel("Number of Observations")
    axes[1, 1].set_xticks(range(len(bird_counts)))
    axes[1, 1].set_xticklabels(bird_counts.index, rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig(filename("data-quality-report"))

def create_carbon_analysis():
    """
    Create a visualization of carbon emissions data over time.
    """
    try:
        print("Loading carbon emissions data...")
        carbon_file = "carbon_emissions_2012_2024.csv"
        if not os.path.exists(carbon_file):
            print(f" Carbon emissions file not found: {carbon_file}")
            return None

        # Load and process carbon data
        carbon_data = pd.read_csv(carbon_file)
        
        # Convert date string to datetime and set as index
        carbon_data['date'] = pd.to_datetime(carbon_data['date'])
        carbon_data.set_index('date', inplace=True)
        
        # Calculate total emissions by year
        yearly_data = carbon_data.groupby('year')['total_emissions_mt'].mean()
        
        # Convert the index to datetime for proper plotting
        yearly_data.index = pd.to_datetime(yearly_data.index.astype(str))
        
        # Create the plot with enhanced styling
        plt.figure(figsize=(14, 7))
        
        # Main emissions line
        plt.plot(yearly_data.index, yearly_data, 
                marker='o', 
                markersize=8,
                linestyle='-', 
                color='#2ecc71', 
                linewidth=2.5, 
                label='CO₂ Emissions',
                markerfacecolor='white',
                markeredgewidth=2)
        
        # Add trend line with confidence interval
        x = np.arange(len(yearly_data))
        z = np.polyfit(x, yearly_data, 1)
        p = np.poly1d(z)
        
        # Calculate confidence interval
        y_hat = p(x)
        y_err = yearly_data - y_hat
        ci = 1.96 * np.std(y_err) / np.sqrt(len(x))
        
        plt.fill_between(yearly_data.index, 
                        y_hat - ci, 
                        y_hat + ci, 
                        color='#2ecc71', 
                        alpha=0.2,
                        label='95% Confidence')
        
        # Add trend line on top
        plt.plot(yearly_data.index, y_hat, 'r--', linewidth=2, label='Trend Line')
        
        # Add data points for each year
        for i, (date, value) in enumerate(yearly_data.items()):
            plt.annotate(f"{value:,.0f} MT", 
                        (date, value),
                        textcoords="offset points",
                        xytext=(0,10 if i%2==0 else -20),
                        ha='center',
                        fontsize=9,
                        bbox=dict(boxstyle='round,pad=0.3', 
                                 fc='white', 
                                 alpha=0.8,
                                 edgecolor='lightgray'))
        
        # Customize the plot
        plt.title('Global CO₂ Emissions Over Time (2012-2024)', 
                 fontsize=16, 
                 pad=20,
                 fontweight='bold')
        
        plt.xlabel('Year', fontsize=12, labelpad=10)
        plt.ylabel('CO₂ Emissions (Million Metric Tons)', fontsize=12, labelpad=10)
        
        # Customize grid and spines
        plt.grid(True, linestyle='--', alpha=0.7, color='#e0e0e0')
        for spine in plt.gca().spines.values():
            spine.set_edgecolor('#dddddd')
        
        # Add legend with custom style
        plt.legend(frameon=True, 
                  framealpha=0.9, 
                  facecolor='white',
                  edgecolor='#dddddd',
                  loc='upper left')
        
        # Add data source and timestamp
        plt.figtext(0.5, -0.05, 
                   f"Data Source: Global Carbon Project | Generated on {datetime.now().strftime('%Y-%m-%d')}",
                   ha='center', 
                   fontsize=9, 
                   color='#666666')
        
        plt.tight_layout()
        
        # Save the figure with high resolution
        output_file = filename("carbon-emissions-trend")
        plt.savefig(output_file, 
                   bbox_inches='tight', 
                   dpi=300,
                   facecolor='white')
        plt.close()
        
        print(f" Carbon emissions visualization saved to {output_file}")
        return output_file
        
    except Exception as e:
        print(f" Error creating carbon emissions visualization: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def main():
    """
    Main function to run enhanced analysis
    """
    print("\nEnhanced Bird Migration Analysis")
    print("="*50)
    
    try:
        # Load the dataset
        data = load_large_dataset()
        if data is None or data.empty:
            print(" No data loaded. Exiting.")
            return
            
        # Create output directory if it doesn't exist
        os.makedirs(OBS_DIR, exist_ok=True)
        
        # Generate visualizations
        print("\nGenerating visualizations...")
        create_enhanced_trajectory_plot(data)
        create_speed_analysis(data)
        create_temporal_analysis(data) 
        create_geographic_analysis(data)
        create_enhanced_map(data)
        create_data_quality_report(data)
        
        # Add carbon emissions analysis
        carbon_plot = create_carbon_analysis()
        if carbon_plot:
            print(f" Successfully generated carbon emissions visualization")
        else:
            print(" Could not generate carbon emissions visualization")
        
        print(f"\nAnalysis complete! Check the '{OBS_DIR}' folder for results.")
        print(f"Generated {len([f for f in os.listdir(OBS_DIR) if f.endswith('.pdf')])} visualization files.")
        
    except Exception as e:
        print(f"\n An error occurred: {str(e)}")
        import traceback
        traceback.print_exc()

def analyze_migration_patterns():
    """
    Analyze real migration patterns and carbon emissions data
    Returns a dictionary with analysis results
    """
    try:
        print("Loading migration and carbon data...")
        
        # Load migration data
        migration_data = pd.read_csv("large_bird_tracking_2012_2024.csv")
        migration_data['date_time'] = pd.to_datetime(migration_data['date_time'])
        migration_data['year'] = migration_data['date_time'].dt.year
        
        # Load carbon data
        carbon_data = pd.read_csv("carbon_emissions_2012_2024.csv")
        carbon_data['date'] = pd.to_datetime(carbon_data['date'])
        carbon_data['year'] = carbon_data['date'].dt.year
        
        # Calculate yearly migration statistics
        yearly_migration = migration_data.groupby('year').agg({
            'speed_2d': 'mean',
            'altitude': 'mean',
            'latitude': lambda x: (x.max() - x.min())  # Latitude range as proxy for migration distance
        }).reset_index()
        
        # Calculate yearly carbon emissions (global average)
        yearly_carbon = carbon_data.groupby('year')['total_emissions_mt'].mean().reset_index()
        
        # Merge the datasets
        combined = pd.merge(yearly_migration, yearly_carbon, on='year')
        
        # Calculate changes from baseline (2012)
        baseline = combined[combined['year'] == 2012].iloc[0]
        combined['speed_change_pct'] = ((combined['speed_2d'] - baseline['speed_2d']) / baseline['speed_2d']) * 100
        combined['altitude_change_pct'] = ((combined['altitude'] - baseline['altitude']) / baseline['altitude']) * 100
        combined['distance_change_pct'] = ((combined['latitude'] - baseline['latitude']) / baseline['latitude']) * 100
        
        # Calculate correlation coefficients
        speed_corr = combined['speed_2d'].corr(combined['total_emissions_mt'])
        alt_corr = combined['altitude'].corr(combined['total_emissions_mt'])
        dist_corr = combined['latitude'].corr(combined['total_emissions_mt'])
        
        # Prepare results
        latest_year = combined[combined['year'] == combined['year'].max()].iloc[0]
        
        return {
            'years': combined['year'].tolist(),
            'speed_changes': combined['speed_change_pct'].round(2).tolist(),
            'altitude_changes': combined['altitude_change_pct'].round(2).tolist(),
            'distance_changes': combined['distance_change_pct'].round(2).tolist(),
            'emissions': combined['total_emissions_mt'].round(2).tolist(),
            'latest_year': int(latest_year['year']),
            'latest_speed_change': round(latest_year['speed_change_pct'], 1),
            'latest_altitude_change': round(latest_year['altitude_change_pct'], 1),
            'latest_distance_change': round(latest_year['distance_change_pct'], 1),
            'correlations': {
                'speed': round(speed_corr, 3),
                'altitude': round(alt_corr, 3),
                'distance': round(dist_corr, 3)
            },
            'status': 'success'
        }
        
    except Exception as e:
        print(f"Error analyzing migration patterns: {str(e)}")
        return {
            'status': 'error',
            'message': str(e)
        }

if __name__ == "__main__":
    main()
