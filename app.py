import os
import subprocess
import json
import math
import pandas as pd
import numpy as np
from flask import Flask, render_template, send_from_directory, redirect, url_for, flash, request, jsonify
from typing import List

# Import advanced forecasting models
try:
    from robust_advanced_models import robust_advanced_forecaster, initialize_robust_advanced_models
    ADVANCED_MODELS_AVAILABLE = True
    print("✅ Using Robust Advanced Models")
except ImportError as e:
    print(f"Advanced models not available: {e}")
    ADVANCED_MODELS_AVAILABLE = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OBS_DIR = os.path.join(BASE_DIR, "observations")

app = Flask(__name__, static_folder="static")
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-key")


def sanitize_for_json(data):
    """Recursively convert NaN/Infinity and NumPy types into JSON-safe values."""
    if isinstance(data, dict):
        return {key: sanitize_for_json(value) for key, value in data.items()}
    if isinstance(data, list):
        return [sanitize_for_json(item) for item in data]
    if isinstance(data, tuple):
        return tuple(sanitize_for_json(item) for item in data)

    if isinstance(data, (np.integer,)):  # type: ignore[arg-type]
        return int(data)
    if isinstance(data, (np.floating, float)):  # type: ignore[arg-type]
        value = float(data)
        if math.isnan(value) or math.isinf(value):
            return None
        return value
    if isinstance(data, (np.bool_, bool)):
        return bool(data)
    if pd.isna(data):
        return None

    return data


def clean_dataframe_for_json(df):
    """Clean a pandas DataFrame for JSON serialization."""
    if df is None or df.empty:
        return df
    
    # Convert all columns to appropriate types
    df = df.copy()
    
    # Replace NaN and inf values
    df = df.replace([np.inf, -np.inf], np.nan)
    
    # Fill NaN with None for JSON serialization
    df = df.where(pd.notnull(df), None)
    
    return df

# Add these helper functions before the route definitions (after the sanitize functions):

def load_bird_data(year):
    """Load bird migration data for a specific year"""
    try:
        # Try to load the main dataset
        if os.path.exists("ebird_observations_2012_2024.csv"):
            df = pd.read_csv("ebird_observations_2012_2024.csv")
            
            # Parse date and extract year
            if 'obsDt' in df.columns:
                df['obsDt'] = pd.to_datetime(df['obsDt'], errors='coerce')
                df['year'] = df['obsDt'].dt.year
                
                # Filter by year
                df = df[df['year'] == year]
                
                if df.empty:
                    return None
                
                return clean_dataframe_for_json(df)
        
        return None
    except Exception as e:
        app.logger.error(f"Error loading bird data: {str(e)}")
        return None


def load_carbon_data(year):
    """Load carbon emissions data for a specific year"""
    try:
        if os.path.exists("carbon_emissions_2012_2024.csv"):
            df = pd.read_csv("carbon_emissions_2012_2024.csv")
            
            if 'year' in df.columns:
                df = df[df['year'] == year]
                
                if df.empty:
                    return None
                
                return clean_dataframe_for_json(df)
        
        return None
    except Exception as e:
        app.logger.error(f"Error loading carbon data: {str(e)}")
        return None


def calculate_migration_stats(bird_data, carbon_data, year):
    """Calculate migration statistics for a given year"""
    try:
        lat_col = None
        lng_col = None
        if bird_data is not None:
            if 'lat' in bird_data.columns:
                lat_col = 'lat'
            elif 'latitude' in bird_data.columns:
                lat_col = 'latitude'

            if 'lng' in bird_data.columns:
                lng_col = 'lng'
            elif 'longitude' in bird_data.columns:
                lng_col = 'longitude'

        stats = {
            "year": year,
            "total_observations": int(len(bird_data)) if bird_data is not None else 0,
            "unique_species": int(bird_data['speciesCode'].nunique()) if bird_data is not None and 'speciesCode' in bird_data.columns else 0,
            "avg_latitude": float(bird_data[lat_col].mean()) if bird_data is not None and lat_col and lat_col in bird_data.columns else None,
            "avg_longitude": float(bird_data[lng_col].mean()) if bird_data is not None and lng_col and lng_col in bird_data.columns else None,
            "total_emissions": float(carbon_data['total_emissions_mt'].sum()) if carbon_data is not None and 'total_emissions_mt' in carbon_data.columns else None
        }
        
        return sanitize_for_json(stats)
    except Exception as e:
        app.logger.error(f"Error calculating stats: {str(e)}")
        return {}


def generate_correlation_analysis(bird_data, carbon_data, year):
    """Generate correlation analysis between bird migration and carbon emissions"""
    try:
        analysis = {
            "year": year,
            "correlation_coefficient": None,
            "p_value": None,
            "interpretation": "Insufficient data for correlation analysis"
        }
        
        # If we have both datasets with sufficient data, calculate correlation
        if bird_data is not None and carbon_data is not None and len(bird_data) > 10:
            # This is a simplified example - you would need to implement proper correlation logic
            analysis["interpretation"] = "Data available for analysis"
        
        return sanitize_for_json(analysis)
    except Exception as e:
        app.logger.error(f"Error in correlation analysis: {str(e)}")
        return {}


def prepare_chart_data(bird_data, carbon_data, year):
    """Prepare data for charts"""
    try:
        chart_data = {
            "migration_timeline": [],
            "emissions_timeline": [],
            "species_distribution": []
        }
        
        if bird_data is not None and 'obsDt' in bird_data.columns:
            # Group by month
            bird_data['month'] = pd.to_datetime(bird_data['obsDt']).dt.month
            monthly_counts = bird_data.groupby('month').size().reset_index(name='count')
            
            chart_data["migration_timeline"] = [
                {"month": int(row['month']), "count": int(row['count'])}
                for _, row in monthly_counts.iterrows()
            ]
        
        if bird_data is not None and 'speciesCode' in bird_data.columns:
            species_counts = bird_data['speciesCode'].value_counts().head(10).reset_index()
            species_counts.columns = ['species', 'count']
            
            chart_data["species_distribution"] = [
                {"species": str(row['species']), "count": int(row['count'])}
                for _, row in species_counts.iterrows()
            ]
        
        return sanitize_for_json(chart_data)
    except Exception as e:
        app.logger.error(f"Error preparing chart data: {str(e)}")
        return {}


def prepare_map_data(bird_data, year):
    """Prepare data for map visualization"""
    try:
        map_data = {
            "observations": [],
            "center": {"lat": 0, "lng": 0},
            "zoom": 4
        }
        
        if bird_data is not None and 'lat' in bird_data.columns and 'lng' in bird_data.columns:
            # Sample data if too many points (for performance)
            if len(bird_data) > 1000:
                bird_data_sample = bird_data.sample(n=1000, random_state=42)
            else:
                bird_data_sample = bird_data
            
            map_data["observations"] = [
                {
                    "lat": float(row['lat']),
                    "lng": float(row['lng']),
                    "species": str(row.get('comName', 'Unknown')),
                    "count": int(row.get('howMany', 1))
                }
                for _, row in bird_data_sample.iterrows()
                if pd.notna(row['lat']) and pd.notna(row['lng'])
            ]
            
            # Calculate center
            if not bird_data['lat'].isna().all() and not bird_data['lng'].isna().all():
                map_data["center"] = {
                    "lat": float(bird_data['lat'].mean()),
                    "lng": float(bird_data['lng'].mean())
                }
        
        return sanitize_for_json(map_data)
    except Exception as e:
        app.logger.error(f"Error preparing map data: {str(e)}")
        return {}
# Test endpoint to verify basic functionality
@app.route('/test')
def test():
    return "Flask is running! This is a test endpoint."


def list_pdfs():
    if not os.path.isdir(OBS_DIR):
        return []
    return sorted([f for f in os.listdir(OBS_DIR) if f.lower().endswith(".pdf")])


def get_available_years():
    """Get available years from the datasets"""
    years = set()

    # Check bird migration data
    if os.path.exists("combined_bird_migration_2012_2024_clean.csv"):
        try:
            df = pd.read_csv("combined_bird_migration_2012_2024_clean.csv")
            if 'year' in df.columns:
                years.update(df['year'].unique())
            elif 'datetime' in df.columns:
                df['datetime'] = pd.to_datetime(df['datetime'], format='mixed')
                years.update(df['datetime'].dt.year.unique())
        except:
            pass

    # Check carbon emissions data
    if os.path.exists("carbon_emissions_2012_2024.csv"):
        try:
            df = pd.read_csv("carbon_emissions_2012_2024.csv")
            if 'year' in df.columns:
                years.update(df['year'].unique())
        except:
            pass

    return sorted(list(years)) if years else list(range(2012, 2025))


def load_carbon_data(year=None):
    """Load carbon emissions data for a specific year"""
    try:
        # Default to 2024 data
        year = year or 2024
        file_path = "carbon_emissions_2012_2024.csv"
        
        if not os.path.exists(file_path):
            print(f"Carbon data file not found: {file_path}")
            return None
            
        # Read the CSV file
        df = pd.read_csv(file_path)
        
        # Convert date column to datetime if it exists
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            df['year'] = df['date'].dt.year
            
        # Filter by year if specified
        if year:
            df = df[df['year'] == year]
            
        return df
        
    except Exception as e:
        print(f"Error loading carbon data: {e}")
        return None
        return None


def load_bird_data(year=None):
    """Load bird migration data. When year is None, returns all years."""
    try:
        file_path = "combined_bird_migration_2012_2024_clean.csv"
        
        if not os.path.exists(file_path):
            print(f"Bird data file not found: {file_path}")
            return None
            
        # Determine whether to filter by year
        filter_year = int(year) if year is not None else None
        if filter_year is not None:
            print(f"Loading bird data for year: {filter_year}")
        else:
            print("Loading bird data for all years")
            
        # Read only necessary columns to save memory
        usecols = ['latitude', 'longitude', 'datetime', 'bird_id', 
                  'speed_ms', 'altitude_m', 'direction_deg', 
                  'data_source', 'abundance', 'year']
        
        # Read the CSV file
        df = pd.read_csv(file_path, usecols=lambda x: x in usecols)
        
        # Ensure year is integer
        df['year'] = df['year'].astype(int)
        
        # Filter by year if requested
        if filter_year is not None:
            df = df[df['year'] == filter_year].copy()
            if df.empty:
                print(f"No data found for year {filter_year}")
                return None
            print(f"Loaded {len(df)} records for year {filter_year}")
        else:
            print(f"Loaded {len(df)} records across all years")
        
        return df
        
    except Exception as e:
        print(f"Error loading bird data: {e}")
        import traceback
        traceback.print_exc()
        return None
        return None


@app.get("/")
def index():
    files = list_pdfs()
    available_years = get_available_years()
    selected_year = request.args.get('year', available_years[-1] if available_years else 2024)

    # Load data for selected year
    carbon_data = load_carbon_data(int(selected_year)) if selected_year else None
    bird_data = load_bird_data(int(selected_year)) if selected_year else None

    return render_template("index.html",
                           files=files,
                           available_years=available_years,
                           selected_year=int(selected_year),
                           carbon_data=carbon_data,
                           bird_data=bird_data)


@app.get("/interactive")
def interactive():
    """Serve the interactive visualization page"""
    return render_template("interactive.html")


@app.get("/status")
def status():
    """Serve the system status page"""
    return render_template("status.html")


@app.get("/pattern-changes")
def pattern_changes():
    """Serve the pattern changes analysis page"""
    return render_template("pattern-changes.html")


@app.get("/open-map")
def open_map():
    """Serve the combined map view with bird and carbon overlays"""
    return render_template("open-map.html")


@app.get("/forecast")
def forecast_page():
    """Serve the dedicated AI forecast page for pattern predictions"""
    return render_template("forecast.html")


@app.get("/map-debug")
def map_debug():
    """Serve the map debugging page"""
    return render_template("map-debug.html")


@app.get("/prediction-status")
def prediction_status():
    """Serve the prediction status page"""
    return render_template("prediction-status.html")


@app.post("/generate")
def generate():
    try:
        # Clean existing PDFs before regenerating
        if os.path.isdir(OBS_DIR):
            for name in os.listdir(OBS_DIR):
                if name.lower().endswith(".pdf"):
                    try:
                        os.remove(os.path.join(OBS_DIR, name))
                    except Exception:
                        # Skip individual delete errors, proceed with others
                        pass

        # Run the enhanced script to regenerate outputs with large dataset
        subprocess.check_call([
            os.path.join(BASE_DIR, ".venv", "Scripts", "python.exe")
            if os.name == "nt" and os.path.exists(os.path.join(BASE_DIR, ".venv", "Scripts", "python.exe"))
            else "python",
            os.path.join(BASE_DIR, "enhanced_tracker.py"),
        ])
        flash("Regenerated PDFs successfully.", "success")
    except Exception as exc:  # noqa: BLE001
        flash(f"Failed to regenerate PDFs: {exc}", "error")
    return redirect(url_for("index"))


@app.get("/files/<path:filename>")
def download_file(filename: str):
    return send_from_directory(OBS_DIR, filename, as_attachment=False)



def _safe_percent_change(current_value, baseline_value):
    """Calculate percent change, guarding against zero or missing baselines."""
    if baseline_value in (None, 0) or pd.isna(baseline_value):
        return None
    try:
        return round(((current_value - baseline_value) / baseline_value) * 100, 1)
    except Exception:
        return None


def _format_trend_text(percent_change, baseline_label):
    """Format human-readable trend text from percent change values."""
    if percent_change is None:
        return f"No baseline comparison available for {baseline_label}."
    direction = "increase" if percent_change > 0 else ("decrease" if percent_change < 0 else "no change")
    return f"{abs(percent_change):.1f}% {direction} vs {baseline_label}."


def calculate_migration_stats(bird_data, carbon_data, year):
    """
    Calculate migration statistics for the given year using real data and format
    the payload to match the expectations of the pattern changes frontend.
    """

    # Default skeleton aligned with frontend expectations
    stats = {
        "migration_activity": 0,
        "migration_trend": "Insufficient data to calculate migration activity trends.",
        "avg_speed": 0,
        "speed_trend": "Speed trend unavailable.",
        "avg_altitude": 0,
        "altitude_trend": "Altitude trend unavailable.",
        "carbon_emissions": 0,
        "carbon_trend": "Carbon emissions trend unavailable.",
        "data_quality": "low"
    }

    if bird_data is None or bird_data.empty:
        return stats

    try:
        # Core aggregates for the current year
        current_speed_kmh = None
        if 'speed_ms' in bird_data.columns:
            speed_mean = bird_data['speed_ms'].mean(skipna=True)
            if not pd.isna(speed_mean):
                current_speed_kmh = speed_mean * 3.6
                stats['avg_speed'] = round(current_speed_kmh, 2)

        if 'altitude_m' in bird_data.columns:
            altitude_mean = bird_data['altitude_m'].mean(skipna=True)
            if not pd.isna(altitude_mean):
                stats['avg_altitude'] = round(altitude_mean, 2)

        if 'abundance' in bird_data.columns:
            current_activity = float(bird_data['abundance'].sum())
        else:
            current_activity = float(len(bird_data))

        # Baseline comparisons (2012 default) and previous year trends
        base_year = 2012
        baseline_label = str(base_year)

        baseline_data = None
        if year != base_year and year > base_year:
            baseline_data = load_bird_data(base_year)

        previous_year_data = None
        if year - 1 >= base_year:
            previous_year_data = load_bird_data(year - 1)

        def _aggregate_activity(dataframe):
            if dataframe is None or dataframe.empty:
                return None
            if 'abundance' in dataframe.columns:
                return float(dataframe['abundance'].sum())
            return float(len(dataframe))

        baseline_activity = _aggregate_activity(baseline_data)
        previous_activity = _aggregate_activity(previous_year_data)

        # Migration activity expressed as percentage of baseline (capped 200%)
        if baseline_activity:
            activity_percent = min(200, round((current_activity / baseline_activity) * 100, 1))
            stats['migration_activity'] = activity_percent
            stats['migration_trend'] = _format_trend_text(
                _safe_percent_change(current_activity, baseline_activity),
                baseline_label
            )
        else:
            stats['migration_activity'] = round(current_activity, 2)

        if previous_activity:
            stats['migration_trend'] += f" Year-over-year change: {_safe_percent_change(current_activity, previous_activity) or 0:.1f}%"

        # Speed trend comparisons
        def _mean_speed_kmh(dataframe):
            if dataframe is None or dataframe.empty or 'speed_ms' not in dataframe.columns:
                return None
            value = dataframe['speed_ms'].mean(skipna=True)
            if pd.isna(value):
                return None
            return value * 3.6

        baseline_speed = _mean_speed_kmh(baseline_data)
        previous_speed = _mean_speed_kmh(previous_year_data)

        speed_trend_change = _safe_percent_change(current_speed_kmh, baseline_speed) if current_speed_kmh is not None else None
        stats['speed_trend'] = _format_trend_text(speed_trend_change, baseline_label)

        if previous_speed and current_speed_kmh is not None:
            yoy_speed_change = _safe_percent_change(current_speed_kmh, previous_speed)
            if yoy_speed_change is not None:
                stats['speed_trend'] += f" Year-over-year change: {yoy_speed_change:+.1f}%"

        # Altitude trends
        def _mean_altitude(dataframe):
            if dataframe is None or dataframe.empty or 'altitude_m' not in dataframe.columns:
                return None
            value = dataframe['altitude_m'].mean(skipna=True)
            if pd.isna(value):
                return None
            return value

        current_altitude = stats['avg_altitude'] or None
        baseline_altitude = _mean_altitude(baseline_data)
        previous_altitude = _mean_altitude(previous_year_data)

        altitude_trend_change = _safe_percent_change(current_altitude, baseline_altitude) if current_altitude is not None else None
        stats['altitude_trend'] = _format_trend_text(altitude_trend_change, baseline_label)

        if previous_altitude and current_altitude is not None:
            yoy_altitude_change = _safe_percent_change(current_altitude, previous_altitude)
            if yoy_altitude_change is not None:
                stats['altitude_trend'] += f" Year-over-year change: {yoy_altitude_change:+.1f}%"

        # Carbon emissions metrics
        if carbon_data is not None and not carbon_data.empty and 'total_emissions_mt' in carbon_data.columns:
            current_emissions = float(carbon_data['total_emissions_mt'].sum())
            stats['carbon_emissions'] = round(current_emissions, 2)

            baseline_carbon = None
            if year != base_year and year > base_year:
                baseline_carbon_df = load_carbon_data(base_year)
                if baseline_carbon_df is not None and not baseline_carbon_df.empty:
                    baseline_carbon = float(baseline_carbon_df['total_emissions_mt'].sum())

            previous_carbon = None
            if year - 1 >= base_year:
                previous_carbon_df = load_carbon_data(year - 1)
                if previous_carbon_df is not None and not previous_carbon_df.empty:
                    previous_carbon = float(previous_carbon_df['total_emissions_mt'].sum())

            carbon_trend_change = _safe_percent_change(current_emissions, baseline_carbon)
            stats['carbon_trend'] = _format_trend_text(carbon_trend_change, baseline_label)

            if previous_carbon:
                yoy_carbon_change = _safe_percent_change(current_emissions, previous_carbon)
                if yoy_carbon_change is not None:
                    stats['carbon_trend'] += f" Year-over-year change: {yoy_carbon_change:+.1f}%"

        # Data quality flag
        stats['data_quality'] = "high"

    except Exception as e:
        app.logger.error(f"Error in calculate_migration_stats: {str(e)}")
        stats['data_quality'] = "error"

    return stats


def generate_correlation_analysis(bird_data, carbon_data, year):
    """
    Generate correlation analysis between bird migration patterns and carbon emissions.
    Uses actual data to calculate meaningful correlations and insights.
    """
    # Initialize result dictionary with default values
    analysis = {
        "summary": "Insufficient data for correlation analysis.",
        "correlation_metrics": {
            "speed_emissions_corr": None,
            "altitude_emissions_corr": None,
            "abundance_emissions_corr": None,
            "avg_speed_kmh": 0.0,
            "avg_altitude_m": 0.0,
            "total_abundance": 0,
            "total_emissions_mt": 0.0,
            "emissions_per_bird": 0.0
        },
        "key_insights": [],
        "data_quality": "low"
    }
    
    # Check if we have the necessary data
    if bird_data is None or carbon_data is None or bird_data.empty or carbon_data.empty:
        return analysis
    
    try:
        # Process bird data
        bird_data_processed = bird_data.copy()
        
        # Convert speed from m/s to km/h if needed
        if 'speed_ms' in bird_data_processed.columns:
            bird_data_processed['speed_kmh'] = bird_data_processed['speed_ms'] * 3.6
        
        # Process carbon data - ensure we have monthly data
        carbon_monthly = carbon_data.groupby(['year', 'month']).agg({
            'total_emissions_mt': 'sum',
            'per_capita_emissions': 'mean',
            'renewable_share': 'mean'
        }).reset_index()
        
        # Calculate monthly aggregates for bird data
        if 'datetime' in bird_data_processed.columns:
            bird_data_processed['date'] = pd.to_datetime(bird_data_processed['datetime'])
            bird_data_processed['month'] = bird_data_processed['date'].dt.month
            
            monthly_bird = bird_data_processed.groupby(['year', 'month']).agg({
                'speed_kmh': 'mean',
                'altitude_m': 'mean',
                'abundance': 'sum',
                'bird_id': 'nunique'
            }).reset_index()
            
            # Merge bird and carbon data on year and month
            merged_data = pd.merge(
                monthly_bird, 
                carbon_monthly, 
                on=['year', 'month'], 
                how='inner'
            )
            
            # Calculate correlations if we have enough data points
            if not merged_data.empty and len(merged_data) > 2:
                try:
                    corr_speed = merged_data['speed_kmh'].corr(merged_data['total_emissions_mt'])
                    corr_altitude = merged_data['altitude_m'].corr(merged_data['total_emissions_mt'])
                    corr_abundance = merged_data['abundance'].corr(merged_data['total_emissions_mt'])
                    
                    analysis['correlation_metrics'].update({
                        "speed_emissions_corr": round(corr_speed, 3) if not pd.isna(corr_speed) else None,
                        "altitude_emissions_corr": round(corr_altitude, 3) if not pd.isna(corr_altitude) else None,
                        "abundance_emissions_corr": round(corr_abundance, 3) if not pd.isna(corr_abundance) else None,
                        "avg_speed_kmh": round(merged_data['speed_kmh'].mean(), 2),
                        "avg_altitude_m": round(merged_data['altitude_m'].mean(), 2),
                        "total_abundance": int(merged_data['abundance'].sum()),
                        "total_emissions_mt": round(merged_data['total_emissions_mt'].sum(), 2),
                        "emissions_per_bird": round(merged_data['total_emissions_mt'].sum() / merged_data['abundance'].sum(), 4) if merged_data['abundance'].sum() > 0 else 0
                    })
                    
                    # Generate insights based on correlations
                    insights = []
                    
                    # Speed correlation insight
                    if abs(corr_speed) > 0.3:
                        trend = "increased" if corr_speed > 0 else "decreased"
                        insights.append({
                            "title": "Flight Speed and Emissions",
                            "description": f"Found a {'strong' if abs(corr_speed) > 0.6 else 'moderate'} {trend} correlation ({corr_speed:.2f}) between carbon emissions and bird flight speeds. This suggests that as emissions {trend}, birds tend to fly {'faster' if corr_speed > 0 else 'slower'}."
                        })
                    
                    # Altitude correlation insight
                    if abs(corr_altitude) > 0.3:
                        trend = "higher" if corr_altitude > 0 else "lower"
                        insights.append({
                            "title": "Flight Altitude and Emissions",
                            "description": f"Found a {'strong' if abs(corr_altitude) > 0.6 else 'moderate'} correlation ({corr_altitude:.2f}) between carbon emissions and flight altitude. Birds are flying at {trend} altitudes in response to changing environmental conditions."
                        })
                    
                    # Abundance correlation insight
                    if abs(corr_abundance) > 0.3:
                        trend = "increase" if corr_abundance > 0 else "decrease"
                        insights.append({
                            "title": "Bird Abundance and Emissions",
                            "description": f"Found a {'strong' if abs(corr_abundance) > 0.6 else 'moderate'} {trend} correlation ({corr_abundance:.2f}) between carbon emissions and bird abundance. This may indicate how changing environmental conditions are affecting bird populations."
                        })
                    
                    # Add default insights if no strong correlations found
                    if not insights:
                        insights.extend([
                            {
                                "title": "Average Flight Characteristics",
                                "description": f"Birds are flying at an average speed of {analysis['correlation_metrics']['avg_speed_kmh']:.1f} km/h and altitude of {analysis['correlation_metrics']['avg_altitude_m']:.0f} meters."
                            },
                            {
                                "title": "Emissions Context",
                                "description": f"Total emissions were {analysis['correlation_metrics']['total_emissions_mt']:,.0f} metric tons, with approximately {analysis['correlation_metrics']['emissions_per_bird']:.4f} metric tons per bird observation."
                            }
                        ])
                    
                    analysis['key_insights'] = insights
                    
                    # Generate summary
                    analysis['summary'] = (
                        f"Analysis of {len(merged_data)} monthly observations in {year} reveals "
                        f"{'significant ' if any(abs(x) > 0.5 for x in [corr_speed, corr_altitude, corr_abundance] if x is not None) else ''}correlations "
                        "between migration patterns and carbon emissions. "
                        f"{len([i for i in [corr_speed, corr_altitude, corr_abundance] if i is not None and abs(i) > 0.3])} "
                        "out of 3 measured relationships showed moderate to strong correlation."
                    )
                    
                    analysis['data_quality'] = "high"
                    
                except Exception as e:
                    app.logger.error(f"Error calculating correlations: {str(e)}")
                    analysis['summary'] = "Error calculating correlations. Some data may be missing or invalid."
                    analysis['data_quality'] = "error"
    
    except Exception as e:
        app.logger.error(f"Error in generate_correlation_analysis: {str(e)}")
        analysis['summary'] = f"Error generating correlation analysis: {str(e)}"
        analysis['data_quality'] = "error"
    
    return analysis


def prepare_chart_data(bird_data, carbon_data, year):
    """
    Prepare comprehensive chart data for visualizing bird migration patterns and carbon emissions.
    Returns data for multiple chart types to highlight different aspects of the data.
    """
    # Initialize default values
    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    
    # Initialize result dictionary
    chart_data = {
        "months": month_names,
        "monthly_activity": {"migration": [0] * 12, "emissions": [0] * 12},
        "speed_altitude": {"speed_kmh": [0] * 12, "altitude_m": [0] * 12},
        "correlation_heatmap": {"x": [], "y": [], "z": []},
        "species_distribution": {},
        "data_quality": "low"
    }
    
    # Check if we have the necessary data
    if bird_data is None or carbon_data is None or bird_data.empty or carbon_data.empty:
        return chart_data
    
    try:
        # Process bird data
        bird_data_processed = bird_data.copy()
        
        # Convert speed from m/s to km/h
        if 'speed_ms' in bird_data_processed.columns:
            bird_data_processed['speed_kmh'] = bird_data_processed['speed_ms'] * 3.6
        
        # Extract month from datetime if available
        if 'datetime' in bird_data_processed.columns:
            bird_data_processed['date'] = pd.to_datetime(bird_data_processed['datetime'])
            bird_data_processed['month'] = bird_data_processed['date'].dt.month
        
        # Process carbon data - ensure we have monthly data
        carbon_monthly = carbon_data.groupby(['year', 'month']).agg({
            'total_emissions_mt': 'sum',
            'per_capita_emissions': 'mean',
            'renewable_share': 'mean'
        }).reset_index()
        
        # If we have monthly data for both datasets, create detailed charts
        if 'month' in bird_data_processed.columns and not bird_data_processed.empty:
            # Calculate monthly aggregates for bird data
            monthly_bird = bird_data_processed.groupby('month').agg({
                'speed_kmh': 'mean',
                'altitude_m': 'mean',
                'abundance': 'sum',
                'bird_id': 'nunique'
            }).reset_index()
            
            # Fill in monthly data
            for _, row in monthly_bird.iterrows():
                month_idx = int(row['month']) - 1  # Convert to 0-based index
                if 0 <= month_idx < 12:  # Ensure month is valid
                    # Monthly activity (normalized 0-100)
                    chart_data['monthly_activity']['migration'][month_idx] = (
                        (row['abundance'] / monthly_bird['abundance'].max()) * 100 
                        if monthly_bird['abundance'].max() > 0 else 0
                    )
                    
                    # Speed and altitude
                    if not pd.isna(row['speed_kmh']):
                        chart_data['speed_altitude']['speed_kmh'][month_idx] = round(row['speed_kmh'], 2)
                    if not pd.isna(row['altitude_m']):
                        chart_data['speed_altitude']['altitude_m'][month_idx] = round(row['altitude_m'], 2)
            
            # Add emissions data (normalized 0-100)
            for _, row in carbon_monthly[carbon_monthly['year'] == year].iterrows():
                month_idx = int(row['month']) - 1
                if 0 <= month_idx < 12:  # Ensure month is valid
                    chart_data['monthly_activity']['emissions'][month_idx] = (
                        (row['total_emissions_mt'] / carbon_monthly['total_emissions_mt'].max()) * 100
                        if carbon_monthly['total_emissions_mt'].max() > 0 else 0
                    )
            
            # Create correlation heatmap data (example: speed vs altitude by month)
            if 'speed_kmh' in bird_data_processed.columns and 'altitude_m' in bird_data_processed.columns:
                # Group by month and calculate mean speed and altitude
                heatmap_data = bird_data_processed.groupby('month').agg({
                    'speed_kmh': 'mean',
                    'altitude_m': 'mean',
                    'abundance': 'sum'
                }).reset_index()
                
                chart_data['correlation_heatmap'] = {
                    'x': [f"{month_names[int(m-1)]}" for m in heatmap_data['month']],
                    'y': [round(s, 2) for s in heatmap_data['speed_kmh']],
                    'z': [round(a, 2) for a in heatmap_data['altitude_m']],
                    'size': [int(a / heatmap_data['abundance'].max() * 50) + 10 for a in heatmap_data['abundance']]
                }
            
            # Add species distribution if bird_id is available
            if 'bird_id' in bird_data_processed.columns and 'abundance' in bird_data_processed.columns:
                species_dist = bird_data_processed.groupby('bird_id').agg({
                    'abundance': 'sum',
                    'speed_kmh': 'mean',
                    'altitude_m': 'mean'
                }).reset_index()
                
                # Get top 10 species by abundance
                top_species = species_dist.nlargest(10, 'abundance')
                
                chart_data['species_distribution'] = {
                    'species': top_species['bird_id'].tolist(),
                    'abundance': top_species['abundance'].tolist(),
                    'avg_speed': [round(s, 2) for s in top_species['speed_kmh']],
                    'avg_altitude': [round(a, 2) for a in top_species['altitude_m']]
                }
            
            chart_data['data_quality'] = "high"
    
    except Exception as e:
        app.logger.error(f"Error in prepare_chart_data: {str(e)}")
        chart_data['data_quality'] = "error"
        
        # Fall back to sample data if there's an error
        chart_data['monthly_activity'] = {
            "migration": [20, 30, 70, 90, 60, 30, 20, 30, 80, 95, 50, 25],
            "emissions": [420 - i * 5 + (i % 3) * 10 for i in range(12)]
        }
    
    return chart_data


def prepare_map_data(bird_data, year):
    """Prepare map data with actual migration routes from bird data"""
    if bird_data is None or bird_data.empty:
        return {"year": year, "routes": []}
            
    try:
        # Determine latitude and longitude column names
        lat_col = None
        lon_col = None
        
        if 'latitude' in bird_data.columns:
            lat_col = 'latitude'
        elif 'lat' in bird_data.columns:
            lat_col = 'lat'
            
        if 'longitude' in bird_data.columns:
            lon_col = 'longitude'
        elif 'lng' in bird_data.columns:
            lon_col = 'lng'
        elif 'lon' in bird_data.columns:
            lon_col = 'lon'
            
        if not lat_col or not lon_col:
            app.logger.warning(f"Missing lat/lon columns. Available: {bird_data.columns.tolist()}")
            return {"year": year, "routes": []}
        
        # Determine bird_id column
        id_col = None
        if 'bird_id' in bird_data.columns:
            id_col = 'bird_id'
        elif 'speciesCode' in bird_data.columns:
            id_col = 'speciesCode'
        elif 'comName' in bird_data.columns:
            id_col = 'comName'
            
        if not id_col:
            app.logger.warning("No bird identifier column found")
            return {"year": year, "routes": []}
        
        # Group by bird_id and create routes
        routes = []
        for bird_id, group in bird_data.groupby(id_col):
            # Sort by date if available
            if 'obsDt' in group.columns:
                group = group.sort_values('obsDt')
            elif 'datetime' in group.columns:
                group = group.sort_values('datetime')
                
            if len(group) < 2:  # Need at least 2 points for a route
                continue
            
            # Filter out rows with missing coordinates
            group = group.dropna(subset=[lat_col, lon_col])
            if len(group) < 2:
                continue
                        
            # Convert to route format
            route = {
                "name": f"Bird {bird_id}",
                "start": [float(group.iloc[0][lat_col]), float(group.iloc[0][lon_col])],
                "end": [float(group.iloc[-1][lat_col]), float(group.iloc[-1][lon_col])],
                "waypoints": [[float(row[lat_col]), float(row[lon_col])] for _, row in group.iloc[1:-1].iterrows()],
                "distance_km": 0,  # Can be calculated if needed
                "duration_days": 0,  # Can be calculated if needed
                "is_predicted": False
            }
            routes.append(route)
                
        return {"year": year, "routes": routes[:50]}  # Limit to 50 routes for performance
                
    except Exception as e:
        app.logger.error(f"Error preparing map data: {str(e)}")
        return {"year": year, "routes": []}


@app.get("/api/carbon-data/<int:year>")
def get_carbon_data(year):
    """API endpoint to get carbon emissions data for a specific year"""
    carbon_data = load_carbon_data(year)
    if carbon_data is None:
        return jsonify({"error": "No carbon data available"}), 404

    # Return summary statistics
    summary = {
        "year": year,
        "total_emissions": float(carbon_data['total_emissions_mt'].sum()),
        "countries": int(carbon_data['country_name'].nunique()),
        "avg_emissions_per_country": float(carbon_data.groupby('country_name')['total_emissions_mt'].sum().mean()),
        "top_emitters": carbon_data.groupby('country_name')['total_emissions_mt'].sum().sort_values(ascending=False).head(5).to_dict(),
        "sector_breakdown": {
            "energy": float(carbon_data['energy_sector'].sum()),
            "transport": float(carbon_data['transport_sector'].sum()),
            "industry": float(carbon_data['industry_sector'].sum()),
            "residential": float(carbon_data['residential_sector'].sum()),
            "agriculture": float(carbon_data['agriculture_sector'].sum())
        }
    }

    return jsonify(summary)


@app.get("/api/bird-data/<int:year>")
def get_bird_data(year):
    """API endpoint to get bird migration data for a specific year"""
    bird_data = load_bird_data(year)
    if bird_data is None or bird_data.empty:
        return jsonify({"error": "No bird data available"}), 404

    # Determine column names
    lat_col = 'latitude' if 'latitude' in bird_data.columns else ('lat' if 'lat' in bird_data.columns else None)
    lon_col = 'longitude' if 'longitude' in bird_data.columns else ('lng' if 'lng' in bird_data.columns else ('lon' if 'lon' in bird_data.columns else None))
    
    # Return summary statistics
    summary = {
        "year": year,
        "total_observations": len(bird_data),
        "unique_birds": int(bird_data['bird_id'].nunique()) if 'bird_id' in bird_data.columns else (int(bird_data['speciesCode'].nunique()) if 'speciesCode' in bird_data.columns else 0),
        "data_sources": int(bird_data['data_source'].nunique()) if 'data_source' in bird_data.columns else 1
    }
    
    # Add geographic range if coordinates exist
    if lat_col and lon_col:
        summary["geographic_range"] = {
            "lat_min": float(bird_data[lat_col].min()),
            "lat_max": float(bird_data[lat_col].max()),
            "lon_min": float(bird_data[lon_col].min()),
            "lon_max": float(bird_data[lon_col].max())
        }
    
    # Add speed and altitude if available
    if 'speed_ms' in bird_data.columns:
        summary["avg_speed"] = float(bird_data['speed_ms'].mean())
    if 'altitude_m' in bird_data.columns:
        summary["avg_altitude"] = float(bird_data['altitude_m'].mean())

    # Include yearly observation history for charts
    summary["yearly_observations"] = []
    try:
        # Try to get all years data
        if os.path.exists("ebird_observations_2012_2024.csv"):
            all_data = pd.read_csv("ebird_observations_2012_2024.csv")
            if 'obsDt' in all_data.columns:
                all_data['obsDt'] = pd.to_datetime(all_data['obsDt'], errors='coerce')
                all_data['year'] = all_data['obsDt'].dt.year
                grouped = all_data.groupby('year').size().reset_index(name='total_observations')
                summary["yearly_observations"] = [
                    {
                        "year": int(row['year']),
                        "total_observations": int(row['total_observations'])
                    }
                    for _, row in grouped.iterrows()
                ]
    except Exception as e:
        app.logger.error(f"Error loading yearly observations: {str(e)}")

    return jsonify(sanitize_for_json(summary))


@app.get("/api/bird-migration-points/<int:year>")
def get_bird_migration_points(year):
    """API endpoint to get bird migration points for visualization"""
    try:
        bird_data = load_bird_data(year)
        if bird_data is None or bird_data.empty:
            return jsonify({"error": f"No bird data available for year {year}"}), 404

        # Determine column names (handle different naming conventions)
        lat_col = None
        lon_col = None
        
        if 'latitude' in bird_data.columns:
            lat_col = 'latitude'
        elif 'lat' in bird_data.columns:
            lat_col = 'lat'
            
        if 'longitude' in bird_data.columns:
            lon_col = 'longitude'
        elif 'lng' in bird_data.columns:
            lon_col = 'lng'
        elif 'lon' in bird_data.columns:
            lon_col = 'lon'
            
        if not lat_col or not lon_col:
            app.logger.error(f"Missing lat/lon columns. Available: {bird_data.columns.tolist()}")
            return jsonify({"error": "Missing latitude/longitude columns in data"}), 500

        # Sample data if too large (for performance)
        if len(bird_data) > 1000:
            bird_data = bird_data.sample(n=1000, random_state=42)

        # Prepare points from the data
        points = []
        for _, row in bird_data.iterrows():
            lat_value = row.get(lat_col)
            lon_value = row.get(lon_col)

            if pd.isna(lat_value) or pd.isna(lon_value):
                continue

            point = {
                'lat': float(lat_value),
                'lon': float(lon_value),  # Use 'lon' to match open-map.html expectations
                'intensity': 1.0,
                'species': str(row.get('comName', row.get('speciesCode', row.get('data_source', 'Unknown'))))
            }

            # Add speed if available
            speed_value = None
            if 'speed_ms' in row:
                speed_value = row.get('speed_ms')
            elif 'speed' in row:
                speed_value = row.get('speed')
                
            if speed_value is not None and not pd.isna(speed_value):
                point['speed'] = float(speed_value)

            # Add altitude if available
            altitude_value = None
            if 'altitude_m' in row:
                altitude_value = row.get('altitude_m')
            elif 'altitude' in row:
                altitude_value = row.get('altitude')
                
            if altitude_value is not None and not pd.isna(altitude_value):
                point['altitude'] = float(altitude_value)

            # Add datetime if available
            if 'obsDt' in row and not pd.isna(row.get('obsDt')):
                point['datetime'] = str(row.get('obsDt'))

            points.append(point)
        
        response_data = {
            'year': year,
            'points': points,
            'total_points': len(points)
        }

        app.logger.info(f"Returning {len(points)} bird migration points for year {year}")
        
        return jsonify(sanitize_for_json(response_data))
        
    except Exception as e:
        app.logger.error(f"Error in get_bird_migration_points: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Error processing bird migration data: {str(e)}"}), 500


@app.get("/api/carbon-emissions-points/<int:year>")
def get_carbon_emissions_points(year):
    """API endpoint to get carbon emissions data for visualization"""
    carbon_data = load_carbon_data(year)
    if carbon_data is None:
        return jsonify({"error": "No carbon data available"}), 404

    # Country coordinates mapping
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

    # Aggregate by country
    country_emissions = carbon_data.groupby('country_name').agg({
        'total_emissions_mt': 'sum',
        'energy_sector': 'sum',
        'transport_sector': 'sum',
        'industry_sector': 'sum',
        'residential_sector': 'sum',
        'agriculture_sector': 'sum'
    }).reset_index()

    # Add coordinates
    points = []
    for _, row in country_emissions.iterrows():
        coords = country_coords.get(row['country_name'], (0, 0))
        if coords[0] != 0:  # Only include countries with coordinates
            points.append({
                "lat": coords[0],
                "lon": coords[1],
                "country": row['country_name'],
                "total_emissions": float(row['total_emissions_mt']),
                "energy": float(row['energy_sector']),
                "transport": float(row['transport_sector']),
                "industry": float(row['industry_sector']),
                "residential": float(row['residential_sector']),
                "agriculture": float(row['agriculture_sector'])
            })

    return jsonify({
        "year": year,
        "points": points,
        "total_countries": len(points)
    })


@app.get("/api/migration-patterns/<int:year>")
def get_migration_patterns(year):
    """
    API endpoint to get migration patterns and carbon impact analysis for a specific year.
    Returns data in the format expected by the pattern-changes.html frontend.
    """
    try:
        # Load data for the specified year
        bird_data = load_bird_data(year)
        carbon_data = load_carbon_data(year)

        if bird_data is None or carbon_data is None:
            return jsonify({"error": "Data not available for the specified year"}), 404

        # Calculate statistics for the year
        stats = calculate_migration_stats(bird_data, carbon_data, year)

        # Generate correlation analysis
        correlation_analysis = generate_correlation_analysis(bird_data, carbon_data, year)

        # Prepare chart data
        chart_data = prepare_chart_data(bird_data, carbon_data, year)

        # Prepare map data
        map_data = prepare_map_data(bird_data, year)

        # Combine all data
        response = {
            "year": year,
            "stats": stats,
            "correlation_analysis": correlation_analysis,
            "chart_data": chart_data,
            "map_data": map_data
        }

        return jsonify(sanitize_for_json(response))

    except Exception as e:
        app.logger.error(f"Error in get_migration_patterns: {str(e)}")
        return jsonify({"error": str(e)}), 500


# -------------------- Enhanced Predictive Modeling (Multi-Dataset) --------------------
def _compute_yearly_migration_centroid():
    """Compute yearly migration metrics from multiple bird datasets.
    Returns DataFrame with columns: year, lat_cen, lon_cen, avg_speed, avg_altitude, migration_intensity
    """
    # Primary dataset
    bird_data = None
    if os.path.exists("combined_bird_migration_2012_2024_clean.csv"):
        try:
            df = pd.read_csv("combined_bird_migration_2012_2024_clean.csv")
            if "year" in df.columns:
                bird_data = df.groupby("year").agg({
                    "latitude": "mean",
                    "longitude": "mean", 
                    "speed_ms": "mean",
                    "altitude_m": "mean"
                }).reset_index()
                bird_data.columns = ["year", "lat_cen", "lon_cen", "avg_speed", "avg_altitude"]
        except Exception:
            pass
    
    # Enhance with BirdCast radar data
    if os.path.exists("birdcast_radar_2013_2024.csv") and bird_data is not None:
        try:
            radar_df = pd.read_csv("birdcast_radar_2013_2024.csv")
            radar_df["date"] = pd.to_datetime(radar_df["date"])
            radar_df["year"] = radar_df["date"].dt.year
            radar_yearly = radar_df.groupby("year").agg({
                "migration_intensity": "mean",
                "total_birds": "sum",
                "mean_speed_ms": "mean"
            }).reset_index()
            bird_data = pd.merge(bird_data, radar_yearly, on="year", how="left")
        except Exception:
            pass
    
    return bird_data


def _compute_yearly_global_emissions():
    """Compute yearly global emissions with enhanced features.
    Returns DataFrame with columns: year, total_emissions, renewable_share, temp_anomaly, etc.
    """
    emissions_data = None
    
    # Primary emissions data
    if os.path.exists("carbon_emissions_2012_2024.csv"):
        try:
            df = pd.read_csv("carbon_emissions_2012_2024.csv")
            if "year" in df.columns and "total_emissions_mt" in df.columns:
                emissions_data = df.groupby("year").agg({
                    "total_emissions_mt": "sum",
                    "energy_sector": "sum",
                    "transport_sector": "sum", 
                    "industry_sector": "sum",
                    "renewable_share": "mean",
                    "per_capita_emissions": "mean"
                }).reset_index()
                emissions_data = emissions_data.rename(columns={"total_emissions_mt": "total_emissions"})
        except Exception:
            pass
    
    # Enhance with global summary data
    if os.path.exists("global_carbon_summary_2012_2024.csv") and emissions_data is not None:
        try:
            global_df = pd.read_csv("global_carbon_summary_2012_2024.csv")
            if "year" in global_df.columns:
                global_features = global_df[["year", "temperature_anomaly", "renewable_share_global", "carbon_budget_remaining"]].copy()
                emissions_data = pd.merge(emissions_data, global_features, on="year", how="left")
        except Exception:
            pass
    
    return emissions_data


def _linear_fit(X, y):
    """Fit ordinary least squares using NumPy. Adds bias term internally."""
    # X is (n, k) without bias; add bias
    Xb = np.hstack([np.ones((X.shape[0], 1)), X])
    coef, *_ = np.linalg.lstsq(Xb, y, rcond=None)
    return coef  # shape (k+1,)


def _linear_predict(coef, X):
    Xb = np.hstack([np.ones((X.shape[0], 1)), X])
    return Xb @ coef


def _train_models():
    """Train enhanced models using multiple features from all datasets."""
    centroids = _compute_yearly_migration_centroid()
    emissions = _compute_yearly_global_emissions()
    if centroids is None or emissions is None:
        return None
    
    df = pd.merge(centroids, emissions, on="year", how="inner")
    if len(df) < 3:
        return None
    
    # Select features for prediction (handle missing values)
    feature_cols = ["year", "total_emissions"]
    
    # Add additional features if available
    optional_features = ["renewable_share", "temperature_anomaly", "energy_sector", "transport_sector"]
    for col in optional_features:
        if col in df.columns and not df[col].isna().all():
            feature_cols.append(col)
    
    # Prepare feature matrix
    X = df[feature_cols].fillna(df[feature_cols].mean()).to_numpy(dtype=float)
    y_lat = df["lat_cen"].to_numpy(dtype=float)
    y_lon = df["lon_cen"].to_numpy(dtype=float)
    
    # Train models
    coef_lat = _linear_fit(X, y_lat)
    coef_lon = _linear_fit(X, y_lon)
    
    # Additional predictions for speed and altitude if available
    coef_speed = None
    coef_altitude = None
    if "avg_speed" in df.columns and not df["avg_speed"].isna().all():
        y_speed = df["avg_speed"].fillna(df["avg_speed"].mean()).to_numpy(dtype=float)
        coef_speed = _linear_fit(X, y_speed)
    if "avg_altitude" in df.columns and not df["avg_altitude"].isna().all():
        y_altitude = df["avg_altitude"].fillna(df["avg_altitude"].mean()).to_numpy(dtype=float)
        coef_altitude = _linear_fit(X, y_altitude)
    
    meta = {
        "years": df["year"].tolist(),
        "last_year": int(df["year"].max()),
        "feature_cols": feature_cols,
        "last_centroid": {
            "lat": float(df.loc[df["year"].idxmax(), "lat_cen"]),
            "lon": float(df.loc[df["year"].idxmax(), "lon_cen"]),
        },
    }
    
    return {
        "coef_lat": coef_lat, 
        "coef_lon": coef_lon,
        "coef_speed": coef_speed,
        "coef_altitude": coef_altitude,
        "meta": meta, 
        "train": df
    }


def _project_emissions_linear(train_df, target_year):
    """Simple linear projection of global emissions vs year."""
    X = train_df[["year"]].to_numpy(dtype=float)
    y = train_df[["total_emissions"]].to_numpy(dtype=float)
    coef = _linear_fit(X, y)  # shape (2,1) effectively; but y is (n,1)
    pred = _linear_predict(coef, np.array([[float(target_year)]])).item()
    return float(pred)


@app.get("/api/forecast-migration/<int:year>")
def forecast_migration(year: int):
    """Enhanced forecast using multiple datasets and features.
    Optional query params: total_emissions, renewable_share, temperature_anomaly
    Returns predicted centroid, speed, altitude, and confidence metrics.
    """
    models = _train_models()
    if models is None:
        return jsonify({"error": "Insufficient data to train model"}), 400

    train_df = models["train"]
    coef_lat = models["coef_lat"]
    coef_lon = models["coef_lon"]
    coef_speed = models.get("coef_speed")
    coef_altitude = models.get("coef_altitude")
    meta = models["meta"]
    feature_cols = meta["feature_cols"]

    # Build feature vector with overrides from query params
    feature_values = {}
    
    # Handle emissions
    override_emissions = request.args.get("total_emissions")
    if override_emissions:
        try:
            feature_values["total_emissions"] = float(override_emissions)
        except ValueError:
            return jsonify({"error": "Invalid total_emissions value"}), 400
    else:
        feature_values["total_emissions"] = _project_emissions_linear(train_df, year)
    
    # Set year
    feature_values["year"] = float(year)
    
    # Handle other optional features with defaults from training data
    for col in feature_cols:
        if col not in feature_values:
            override_val = request.args.get(col)
            if override_val:
                try:
                    feature_values[col] = float(override_val)
                except ValueError:
                    pass
            else:
                # Use mean from training data or reasonable default
                if col in train_df.columns:
                    feature_values[col] = float(train_df[col].mean())
                else:
                    feature_values[col] = 0.0
    
    # Build feature vector in correct order
    X_pred = np.array([[feature_values[col] for col in feature_cols]])
    
    # Make predictions
    lat_pred = float(_linear_predict(coef_lat, X_pred).item())
    lon_pred = float(_linear_predict(coef_lon, X_pred).item())
    
    predictions = {
        "lat": lat_pred,
        "lon": lon_pred
    }
    
    # Additional predictions if models available
    if coef_speed is not None:
        speed_pred = float(_linear_predict(coef_speed, X_pred).item())
        predictions["speed_ms"] = max(0, speed_pred)  # Speed can't be negative
    
    if coef_altitude is not None:
        altitude_pred = float(_linear_predict(coef_altitude, X_pred).item())
        predictions["altitude_m"] = max(0, altitude_pred)  # Altitude can't be negative

    last = meta["last_centroid"]
    result = {
        "year": year,
        "model_features": feature_cols,
        "inputs": feature_values,
        "predicted_centroid": {"lat": lat_pred, "lon": lon_pred},
        "additional_predictions": {k: v for k, v in predictions.items() if k not in ["lat", "lon"]},
        "last_observed": {"year": meta["last_year"], **last},
        "delta_from_last": {"dlat": lat_pred - last["lat"], "dlon": lon_pred - last["lon"]},
        "training_years": meta["years"],
        "data_quality": {
            "training_samples": len(train_df),
            "features_used": len(feature_cols)
        }
    }
    return jsonify(result)


@app.get("/api/forecast-period/<int:start_year>/<int:end_year>")
def forecast_time_period(start_year: int, end_year: int):
    """Forecast migration patterns over a time period with automatic carbon prediction.
    Returns year-by-year predictions with auto-calculated emissions.
    """
    if end_year <= start_year:
        return jsonify({"error": "End year must be greater than start year"}), 400
    
    if end_year - start_year > 20:
        return jsonify({"error": "Maximum prediction period is 20 years"}), 400
    
    # Get emission scenario from query params
    emission_scenario = request.args.get("emission_scenario", "auto")
    custom_growth = request.args.get("custom_growth", "3.0")
    
    try:
        custom_growth = float(custom_growth)
    except ValueError:
        custom_growth = 3.0
    
    models = _train_models()
    if models is None:
        return jsonify({"error": "Insufficient data to train model"}), 400
    
    train_df = models["train"]
    predictions = []
    
    # Calculate emission growth rates based on scenario
    if emission_scenario == "low":
        growth_rate = 0.02  # 2% yearly
    elif emission_scenario == "medium":
        growth_rate = 0.04  # 4% yearly
    elif emission_scenario == "high":
        growth_rate = 0.06  # 6% yearly
    elif emission_scenario == "custom":
        growth_rate = custom_growth / 100.0
    else:  # auto
        # Calculate historical growth rate from data
        if len(train_df) > 1:
            years = train_df["year"].values
            emissions = train_df["total_emissions"].values
            # Simple linear growth rate calculation
            growth_rate = (emissions[-1] - emissions[0]) / (emissions[0] * (years[-1] - years[0]))
        else:
            growth_rate = 0.03  # Default 3%
    
    # Generate predictions for each year
    base_emissions = train_df["total_emissions"].iloc[-1] if len(train_df) > 0 else 35000
    
    for year in range(start_year, end_year + 1):
        years_from_base = year - train_df["year"].iloc[-1] if len(train_df) > 0 else year - 2024
        projected_emissions = base_emissions * (1 + growth_rate) ** years_from_base
        
        # Use the existing forecast endpoint logic
        try:
            # Simulate the forecast_migration call
            coef_lat = models["coef_lat"]
            coef_lon = models["coef_lon"]
            coef_speed = models.get("coef_speed")
            coef_altitude = models.get("coef_altitude")
            meta = models["meta"]
            feature_cols = meta["feature_cols"]
            
            # Build feature vector
            feature_values = {"year": float(year), "total_emissions": float(projected_emissions)}
            
            # Fill in other features with training data means
            for col in feature_cols:
                if col not in feature_values and col in train_df.columns:
                    feature_values[col] = float(train_df[col].mean())
            
            X_pred = np.array([[feature_values[col] for col in feature_cols]])
            
            # Make predictions
            lat_pred = float(_linear_predict(coef_lat, X_pred).item())
            lon_pred = float(_linear_predict(coef_lon, X_pred).item())
            
            prediction = {
                "year": year,
                "predicted_centroid": {"lat": lat_pred, "lon": lon_pred},
                "projected_emissions": projected_emissions,
                "emission_growth_rate": growth_rate * 100
            }
            
            # Add speed/altitude if available
            if coef_speed is not None:
                speed_pred = float(_linear_predict(coef_speed, X_pred).item())
                prediction["predicted_speed"] = max(0, speed_pred)
            
            if coef_altitude is not None:
                altitude_pred = float(_linear_predict(coef_altitude, X_pred).item())
                prediction["predicted_altitude"] = max(0, altitude_pred)
            
            predictions.append(prediction)
            
        except Exception as e:
            continue  # Skip years that fail
    
    if not predictions:
        return jsonify({"error": "No predictions could be generated"}), 400
    
    # Calculate summary statistics
    start_pred = predictions[0]
    end_pred = predictions[-1]
    
    lat_change = end_pred["predicted_centroid"]["lat"] - start_pred["predicted_centroid"]["lat"]
    lon_change = end_pred["predicted_centroid"]["lon"] - start_pred["predicted_centroid"]["lon"]
    total_distance = (lat_change**2 + lon_change**2)**0.5
    
    result = {
        "start_year": start_year,
        "end_year": end_year,
        "emission_scenario": emission_scenario,
        "predictions": predictions,
        "summary": {
            "total_lat_change": lat_change,
            "total_lon_change": lon_change,
            "total_distance": total_distance,
            "avg_yearly_lat_change": lat_change / (end_year - start_year),
            "avg_yearly_lon_change": lon_change / (end_year - start_year),
            "emission_growth_rate_percent": growth_rate * 100
        },
        "model_info": {
            "features_used": len(feature_cols),
            "training_samples": len(train_df),
            "training_years": meta["years"]
        }
    }
    
    return jsonify(result)


@app.get("/api/advanced-forecast/<int:year>")
def advanced_forecast_single(year: int):
    """Advanced forecast with uncertainty bands and ensemble models"""
    if not ADVANCED_MODELS_AVAILABLE:
        return jsonify({"error": "Advanced models not available"}), 503
    
    # Get optional parameters
    species = request.args.get("species", "all")
    emission_scenario = request.args.get("emission_scenario", "auto")
    
    try:
        result = robust_advanced_forecaster.predict_with_uncertainty(
            year=year,
            species=species,
            emission_scenario=emission_scenario
        )
        
        if "error" in result:
            return jsonify(result), 400
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": f"Advanced forecast failed: {str(e)}"}), 500


@app.get("/api/advanced-forecast-period/<int:start_year>/<int:end_year>")
def advanced_forecast_period(start_year: int, end_year: int):
    """Advanced time period forecast with uncertainty quantification"""
    if not ADVANCED_MODELS_AVAILABLE:
        return jsonify({"error": "Advanced models not available"}), 503
    
    if end_year <= start_year:
        return jsonify({"error": "End year must be greater than start year"}), 400
    
    if end_year - start_year > 20:
        return jsonify({"error": "Maximum prediction period is 20 years"}), 400
    
    species = request.args.get("species", "all")
    emission_scenario = request.args.get("emission_scenario", "auto")
    
    try:
        predictions = []
        
        for year in range(start_year, end_year + 1):
            result = robust_advanced_forecaster.predict_with_uncertainty(
                year=year,
                species=species,
                emission_scenario=emission_scenario
            )
            
            if "error" not in result:
                predictions.append(result)
        
        if not predictions:
            return jsonify({"error": "No predictions could be generated"}), 400
        
        # Calculate summary statistics with uncertainty
        summary = calculate_advanced_summary(predictions)
        
        return jsonify({
            "start_year": start_year,
            "end_year": end_year,
            "species": species,
            "emission_scenario": emission_scenario,
            "predictions": predictions,
            "summary": summary,
            "model_info": robust_advanced_forecaster.get_model_summary()
        })
        
    except Exception as e:
        return jsonify({"error": f"Advanced period forecast failed: {str(e)}"}), 500


@app.get("/api/model-performance")
def get_model_performance():
    """Get detailed model performance metrics and feature importance"""
    if not ADVANCED_MODELS_AVAILABLE:
        return jsonify({"error": "Advanced models not available"}), 503
    
    try:
        summary = robust_advanced_forecaster.get_model_summary()
        return jsonify(summary)
    except Exception as e:
        return jsonify({"error": f"Could not get model performance: {str(e)}"}), 500


@app.get("/api/species-list")
def get_available_species():
    """Get list of available species for modeling"""
    if not ADVANCED_MODELS_AVAILABLE:
        return jsonify({"error": "Advanced models not available"}), 503
    
    try:
        species_list = list(robust_advanced_forecaster.models.keys()) if robust_advanced_forecaster.models else []
        return jsonify({
            "species": species_list,
            "count": len(species_list)
        })
    except Exception as e:
        return jsonify({"error": f"Could not get species list: {str(e)}"}), 500


def calculate_advanced_summary(predictions):
    """Calculate summary statistics with uncertainty propagation"""
    if not predictions:
        return {}
    
    # Extract latitude and longitude predictions with uncertainty
    lat_preds = []
    lon_preds = []
    lat_uncertainties = []
    lon_uncertainties = []
    
    for pred in predictions:
        if 'predictions' in pred:
            if 'latitude_mean' in pred['predictions']:
                lat_data = pred['predictions']['latitude_mean']
                lat_preds.append(lat_data['prediction'])
                lat_uncertainties.append(lat_data['uncertainty'])
            
            if 'longitude_mean' in pred['predictions']:
                lon_data = pred['predictions']['longitude_mean']
                lon_preds.append(lon_data['prediction'])
                lon_uncertainties.append(lon_data['uncertainty'])
    
    if not lat_preds or not lon_preds:
        return {"error": "No valid predictions found"}
    
    # Calculate changes with uncertainty
    lat_change = lat_preds[-1] - lat_preds[0] if len(lat_preds) > 1 else 0
    lon_change = lon_preds[-1] - lon_preds[0] if len(lon_preds) > 1 else 0
    
    # Propagate uncertainty (simplified - assumes independence)
    lat_change_uncertainty = (lat_uncertainties[-1]**2 + lat_uncertainties[0]**2)**0.5 if len(lat_uncertainties) > 1 else 0
    lon_change_uncertainty = (lon_uncertainties[-1]**2 + lon_uncertainties[0]**2)**0.5 if len(lon_uncertainties) > 1 else 0
    
    total_distance = (lat_change**2 + lon_change**2)**0.5
    distance_uncertainty = ((lat_change * lat_change_uncertainty)**2 + (lon_change * lon_change_uncertainty)**2)**0.5 / max(total_distance, 0.001)
    
    years_span = len(predictions) - 1 if len(predictions) > 1 else 1
    
    # Calculate emission growth rate
    emission_growth_rate = 0.0
    if len(predictions) > 1:
        start_emissions = predictions[0].get('projected_emissions', 0)
        end_emissions = predictions[-1].get('projected_emissions', 0)
        if start_emissions > 0 and end_emissions > 0:
            # Calculate annual growth rate
            emission_growth_rate = ((end_emissions / start_emissions) ** (1 / years_span) - 1) * 100
    
    return {
        "total_lat_change": lat_change,
        "total_lon_change": lon_change,
        "total_distance": total_distance,
        "avg_yearly_lat_change": lat_change / years_span,
        "avg_yearly_lon_change": lon_change / years_span,
        "emission_growth_rate_percent": emission_growth_rate,
        "uncertainty": {
            "lat_change_uncertainty": lat_change_uncertainty,
            "lon_change_uncertainty": lon_change_uncertainty,
            "distance_uncertainty": distance_uncertainty,
            "avg_lat_uncertainty": float(np.mean(lat_uncertainties)) if lat_uncertainties else 0,
            "avg_lon_uncertainty": float(np.mean(lon_uncertainties)) if lon_uncertainties else 0
        },
        "confidence_intervals": {
            "lat_change_95ci": {
                "lower": lat_change - 1.96 * lat_change_uncertainty,
                "upper": lat_change + 1.96 * lat_change_uncertainty
            },
            "lon_change_95ci": {
                "lower": lon_change - 1.96 * lon_change_uncertainty,
                "upper": lon_change + 1.96 * lon_change_uncertainty
            }
        }
    }


# Initialize advanced models on startup (Flask 3.0 compatible)
def initialize_models():
    """Initialize advanced models when the app starts"""
    if ADVANCED_MODELS_AVAILABLE:
        print("Initializing simplified advanced forecasting models...")
        try:
            success = initialize_robust_advanced_models()
            if success:
                print("✅ Simplified Advanced models initialized successfully")
            else:
                print("⚠️ Simplified Advanced models initialization failed")
        except Exception as e:
            print(f"❌ Error initializing simplified advanced models: {e}")

# Call initialization when module loads
if ADVANCED_MODELS_AVAILABLE:
    try:
        initialize_models()
    except Exception as e:
        print(f"Warning: Could not initialize advanced models: {e}")

# Ensure the static folder exists
if not os.path.exists('static'):
    os.makedirs('static')

# Ensure the observations directory exists
if not os.path.exists('observations'):
    os.makedirs('observations')

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Starting Flask server on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=True, use_reloader=False)
