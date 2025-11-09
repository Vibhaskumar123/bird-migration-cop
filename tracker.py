import os
import matplotlib.pyplot as plt
import cartopy.feature as cfeature
import cartopy.crs as ccrs
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

plt.style.use("ggplot")
colors = ["#2563eb", "#16a34a", "#f59e0b"]

# Output directory and filename helpers
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OBS_DIR = os.path.join(BASE_DIR, "observations")
os.makedirs(OBS_DIR, exist_ok=True)
date_stamp = datetime.now().strftime("%Y%m%d")

# Map original CSV bird names to display names
DISPLAY_NAME = {
    "Eric": "Aurora",
    "Sanne": "Zephyr",
    "Nico": "Orion",
}

def label_for(name: str) -> str:
    return DISPLAY_NAME.get(name, name)

def filename(*parts: str) -> str:
    base = "-".join(parts)
    return os.path.join(OBS_DIR, f"{base}-{date_stamp}.pdf")

data = pd.read_csv("bird_tracking.csv")
names = pd.unique(data.bird_name)
eric = (data.bird_name == "Eric")

# PART 1 - TRAJECTORY

plt.figure(figsize=(8,8))
for bird, c in zip(names, colors):
    ind = (data.bird_name == bird)
    x, y = data.longitude[ind], data.latitude[ind]
    plt.plot(x, y, ".", label=label_for(bird), color=c, alpha=0.9)

plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.legend(loc="upper left")
plt.title("Flight Routes")
plt.tight_layout()
plt.savefig(filename("routes"))

# PART 2 - ALL BIRDS' SPEED ANALYSIS

for i, (name, c) in enumerate(zip(names, colors)):
    bird_data = (data.bird_name == name)
    speed = data.speed_2d[bird_data]
    ind = np.isnan(speed)

    plt.figure(figsize=(9,4.5))
    plt.hist(speed[~ind], bins=np.linspace(0, 30, 24), density=True, color=c, edgecolor="#111", alpha=0.85)
    plt.xlabel("2D speed (m/s)")
    plt.ylabel("Frequency")
    plt.title(f"Speed Distribution - {label_for(name)}")
    plt.tight_layout()
    plt.savefig(filename(f"{label_for(name).lower()}-speed"))

# PART 3 - ALL BIRDS' TIMEPLOTS

timestamps = []
for i in range(len(data)):
    time = data.date_time.iloc[i][:-3]
    time = datetime.strptime(time, "%Y-%m-%d %H:%M:%S")
    timestamps.append(time)
    
data["timestamp"] = pd.Series(timestamps, index=data.index)

for i, (name, c) in enumerate(zip(names, colors)):
    bird_data = (data.bird_name == name)
    bird_subset = data[bird_data].copy()
    times = bird_subset.timestamp.reset_index(drop=True)
    if len(times) > 0:
        elapsed_time = [time-times.iloc[0] for time in times]
        elapsed_days = np.array(elapsed_time) / timedelta(days=1)

        plt.figure(figsize=(9,4.5))
        plt.plot(elapsed_days, color=c)
        plt.xlabel("Observations")
        plt.ylabel("Elapsed time (days)")
        plt.title(f"Observation Timeline - {label_for(name)}")
        plt.tight_layout()
        plt.savefig(filename(f"{label_for(name).lower()}-timeline"))

# PART 4 - ALL BIRDS' MIGRATION PATTERNS

for i, (name, c) in enumerate(zip(names, colors)):
    bird_data = (data.bird_name == name)
    bird_subset = data[bird_data].copy()
    times = bird_subset.timestamp.reset_index(drop=True)
    if len(times) > 0:
        elapsed_time = [time-times.iloc[0] for time in times]
        elapsed_days = np.array(elapsed_time) / timedelta(days=1)
        
        inds = []
        speeds = []
        next_day = 1
        for j, t in enumerate(elapsed_days):
            if t < next_day:
                inds.append(j)
            else:
                # Compute mean speed and clean
                bird_speeds = bird_subset.speed_2d.reset_index(drop=True)
                if len(inds) > 0:
                    mean = np.mean(bird_speeds.iloc[inds])
                    speeds.append(mean)
                next_day += 1; inds = []

        if speeds:  # Only plot if we have data
            plt.figure(figsize=(9,6))
            plt.plot(speeds, color=c)
            plt.xlabel("Day")
            plt.ylabel("Mean speed (m/s)")
            plt.title(f"Daily Mean Speed - {label_for(name)}")
            plt.tight_layout()
            plt.savefig(filename(f"{label_for(name).lower()}-pattern"))

# PART 5 - THE MAP

try:
    plt.figure(figsize=(12,10))
    ax = plt.axes(projection=ccrs.Mercator())
    ax.set_extent((-25.0, 20.0, 52.0, 10.0))
    ax.add_feature(cfeature.LAND, color='#2d3748', alpha=0.8)
    ax.add_feature(cfeature.OCEAN, color='#1a365d', alpha=0.9)
    ax.add_feature(cfeature.COASTLINE, color='#4a5568', linewidth=1.5)
    ax.add_feature(cfeature.BORDERS, linestyle=":", color='#718096', alpha=0.7)

    # Updated colors for better contrast and visual appeal
    map_colors = ["#e53e3e", "#38a169", "#3182ce"]  # Red, Green, Blue
    
    # Calculate time period for each bird
    data["datetime"] = pd.to_datetime(data.date_time)
    start_date = data["datetime"].min().strftime("%Y-%m-%d")
    end_date = data["datetime"].max().strftime("%Y-%m-%d")
    
    for i, (name, c) in enumerate(zip(names, map_colors)):
        ind = (data["bird_name"] == name)
        x, y = data.longitude[ind], data.latitude[ind]
        times = data["datetime"][ind]
        
        # Plot trajectory with time-based coloring
        # Convert timestamps to numeric values for color mapping
        if len(times) > 0:
            time_numeric = pd.to_numeric(times)
            scatter = ax.scatter(x, y, c=time_numeric, transform=ccrs.Geodetic(), 
                               label=label_for(name), cmap='viridis', 
                               alpha=0.7, s=8, vmin=pd.to_numeric(data["datetime"]).min(), 
                               vmax=pd.to_numeric(data["datetime"]).max())
            
            # Add start/end markers
            ax.plot(x.iloc[0], y.iloc[0], 'o', color=c, markersize=8, 
                   transform=ccrs.Geodetic(), markeredgecolor='white', markeredgewidth=2)
            ax.plot(x.iloc[-1], y.iloc[-1], 's', color=c, markersize=8, 
                   transform=ccrs.Geodetic(), markeredgecolor='white', markeredgewidth=2)
        else:
            # Fallback: plot without time coloring
            scatter = ax.scatter(x, y, transform=ccrs.Geodetic(), 
                               label=label_for(name), color=c, alpha=0.7, s=8)
            
            # Add start/end markers for fallback case too
            if len(x) > 0:
                ax.plot(x.iloc[0], y.iloc[0], 'o', color=c, markersize=8, 
                       transform=ccrs.Geodetic(), markeredgecolor='white', markeredgewidth=2)
                ax.plot(x.iloc[-1], y.iloc[-1], 's', color=c, markersize=8, 
                       transform=ccrs.Geodetic(), markeredgecolor='white', markeredgewidth=2)
    
    # Add location labels
    locations = [
        {"name": "Iceland", "lon": -19.0, "lat": 64.0},
        {"name": "Ireland", "lon": -8.0, "lat": 53.0},
        {"name": "Portugal", "lon": -8.0, "lat": 39.0},
        {"name": "Spain", "lon": -3.0, "lat": 40.0},
        {"name": "France", "lon": 2.0, "lat": 46.0},
        {"name": "Morocco", "lon": -7.0, "lat": 32.0}
    ]
    
    for loc in locations:
        ax.text(loc["lon"], loc["lat"], loc["name"], 
               transform=ccrs.Geodetic(), fontsize=10, 
               bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8),
               ha='center', va='center')

    plt.legend(loc="upper left", framealpha=0.9)
    plt.title(f"Bird Migration Map\nPeriod: {start_date} to {end_date}\n• Start locations (circles)\n• End locations (squares)", 
              fontsize=14, pad=20)
    
    # Add colorbar for time progression
    cbar = plt.colorbar(scatter, ax=ax, orientation='horizontal', 
                       pad=0.05, shrink=0.8, aspect=30)
    cbar.set_label('Time Progression', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(filename("migration-map"))
except Exception as e:
    print("Skipping map generation due to error:", e)

# PART 6 - ALL BIRDS' MIGRATION PATTERN

datetimes = pd.to_datetime(data.date_time)
data["date"] = datetimes.dt.date
birds = data.groupby("bird_name")

plt.figure(figsize=(9,6))
plt.title("Migration Patterns - Daily Mean Speed")
for name, c in zip(names, colors):
    bird = birds.get_group(name).groupby("date")
    speed = bird.speed_2d.mean()
    speed.plot(label=label_for(name), color=c)

plt.legend(loc="upper left")
plt.tight_layout()
plt.savefig(filename("patterns"))
