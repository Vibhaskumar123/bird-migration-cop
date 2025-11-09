#!/usr/bin/env python3
"""
Carbon Emissions Data Generator
Creates comprehensive carbon emissions dataset for 2012-2024
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def create_carbon_emissions_dataset():
    """
    Create a comprehensive carbon emissions dataset for 2012-2024
    """
    print("Creating carbon emissions dataset for 2012-2024...")
    
    # Generate sample data for multiple countries/regions over 2012-2024
    np.random.seed(42)
    
    # Create date range from 2012 to 2024
    start_date = datetime(2012, 1, 1)
    end_date = datetime(2024, 12, 31)
    
    # Countries/regions with their characteristics
    countries = [
        {"name": "United States", "code": "US", "base_emissions": 5000, "trend": -0.02, "seasonality": 0.1},
        {"name": "China", "code": "CN", "base_emissions": 10000, "trend": 0.01, "seasonality": 0.15},
        {"name": "European Union", "code": "EU", "base_emissions": 3500, "trend": -0.03, "seasonality": 0.12},
        {"name": "India", "code": "IN", "base_emissions": 2500, "trend": 0.02, "seasonality": 0.08},
        {"name": "Russia", "code": "RU", "base_emissions": 1800, "trend": -0.01, "seasonality": 0.2},
        {"name": "Japan", "code": "JP", "base_emissions": 1200, "trend": -0.02, "seasonality": 0.1},
        {"name": "Brazil", "code": "BR", "base_emissions": 800, "trend": 0.005, "seasonality": 0.05},
        {"name": "Canada", "code": "CA", "base_emissions": 600, "trend": -0.01, "seasonality": 0.15},
        {"name": "Australia", "code": "AU", "base_emissions": 400, "trend": -0.005, "seasonality": 0.08},
        {"name": "South Korea", "code": "KR", "base_emissions": 600, "trend": 0.01, "seasonality": 0.12},
        {"name": "Mexico", "code": "MX", "base_emissions": 500, "trend": 0.01, "seasonality": 0.06},
        {"name": "United Kingdom", "code": "GB", "base_emissions": 400, "trend": -0.03, "seasonality": 0.1},
        {"name": "Germany", "code": "DE", "base_emissions": 800, "trend": -0.02, "seasonality": 0.12},
        {"name": "France", "code": "FR", "base_emissions": 350, "trend": -0.02, "seasonality": 0.08},
        {"name": "Italy", "code": "IT", "base_emissions": 300, "trend": -0.01, "seasonality": 0.1},
        {"name": "Spain", "code": "ES", "base_emissions": 250, "trend": -0.01, "seasonality": 0.08},
        {"name": "Netherlands", "code": "NL", "base_emissions": 150, "trend": -0.02, "seasonality": 0.1},
        {"name": "Belgium", "code": "BE", "base_emissions": 100, "trend": -0.01, "seasonality": 0.08},
        {"name": "Denmark", "code": "DK", "base_emissions": 50, "trend": -0.02, "seasonality": 0.1},
        {"name": "Sweden", "code": "SE", "base_emissions": 40, "trend": -0.01, "seasonality": 0.12}
    ]
    
    all_emissions_data = []
    
    for country in countries:
        # Generate monthly emissions data for this country
        current_date = start_date
        year_counter = 0
        
        while current_date <= end_date:
            # Calculate year progression for trend
            years_elapsed = (current_date - start_date).days / 365.25
            
            # Add seasonal patterns (higher in winter due to heating)
            month = current_date.month
            day_of_year = current_date.timetuple().tm_yday
            
            # Winter heating effect (higher emissions in winter)
            if month in [12, 1, 2]:  # Winter months
                seasonal_factor = 1 + country["seasonality"]
            elif month in [6, 7, 8]:  # Summer months
                seasonal_factor = 1 - country["seasonality"] * 0.5
            else:  # Spring/Fall
                seasonal_factor = 1
            
            # Add economic cycle effects (recession in 2020)
            if 2020 <= current_date.year <= 2021:
                covid_factor = 0.85  # 15% reduction during COVID
            else:
                covid_factor = 1.0
            
            # Calculate base emissions with trend
            base_emissions = country["base_emissions"] * (1 + country["trend"] * years_elapsed)
            
            # Add random variation
            random_factor = np.random.normal(1.0, 0.05)  # 5% standard deviation
            
            # Calculate final emissions
            monthly_emissions = base_emissions * seasonal_factor * covid_factor * random_factor
            
            # Add sector breakdown
            sectors = {
                "energy": monthly_emissions * 0.4,  # 40% energy sector
                "transport": monthly_emissions * 0.25,  # 25% transport
                "industry": monthly_emissions * 0.2,  # 20% industry
                "residential": monthly_emissions * 0.1,  # 10% residential
                "agriculture": monthly_emissions * 0.05  # 5% agriculture
            }
            
            # Create emission record
            emission_record = {
                'date': current_date.strftime('%Y-%m-%d'),
                'year': current_date.year,
                'month': current_date.month,
                'quarter': (current_date.month - 1) // 3 + 1,
                'country_name': country["name"],
                'country_code': country["code"],
                'total_emissions_mt': monthly_emissions,
                'energy_sector': sectors["energy"],
                'transport_sector': sectors["transport"],
                'industry_sector': sectors["industry"],
                'residential_sector': sectors["residential"],
                'agriculture_sector': sectors["agriculture"],
                'per_capita_emissions': monthly_emissions / np.random.uniform(50, 500),  # Population varies
                'gdp_emissions_intensity': monthly_emissions / np.random.uniform(1000, 10000),  # GDP varies
                'renewable_share': max(0, min(1, np.random.normal(0.3, 0.1))),  # Renewable energy share
                'carbon_price': np.random.uniform(5, 50),  # Carbon price per ton
                'emissions_trend': country["trend"],
                'seasonal_factor': seasonal_factor,
                'covid_impact': covid_factor
            }
            
            all_emissions_data.append(emission_record)
            
            # Move to next month
            if current_date.month == 12:
                current_date = current_date.replace(year=current_date.year + 1, month=1)
            else:
                current_date = current_date.replace(month=current_date.month + 1)
    
    # Convert to DataFrame
    df = pd.DataFrame(all_emissions_data)
    
    # Sort by date and country
    df = df.sort_values(['date', 'country_name'])
    
    print(f"Created carbon emissions dataset with {len(df)} records")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    print(f"Countries: {df['country_name'].nunique()}")
    print(f"Total emissions: {df['total_emissions_mt'].sum():,.0f} MT CO2")
    
    return df

def create_global_carbon_summary():
    """
    Create global carbon emissions summary by year
    """
    print("Creating global carbon emissions summary...")
    
    # Generate global emissions data
    np.random.seed(42)
    
    years = list(range(2012, 2025))
    global_data = []
    
    for year in years:
        # Global emissions trend (slight increase then decrease)
        if year <= 2019:
            base_global = 36000 + (year - 2012) * 200  # Slight increase
        elif year == 2020:
            base_global = 36000 + 7 * 200 - 2000  # COVID drop
        elif year == 2021:
            base_global = 36000 + 7 * 200 - 1000  # Partial recovery
        else:
            base_global = 36000 + 7 * 200 - (year - 2021) * 500  # Decline trend
        
        # Add random variation
        global_emissions = base_global * np.random.normal(1.0, 0.02)
        
        # Calculate per capita (assuming global population growth)
        global_population = 7.0 + (year - 2012) * 0.08  # Billion people
        per_capita = global_emissions / global_population
        
        global_data.append({
            'year': year,
            'global_emissions_mt': global_emissions,
            'global_population_billion': global_population,
            'per_capita_emissions': per_capita,
            'temperature_anomaly': (year - 2012) * 0.1 + np.random.normal(0, 0.05),  # Temperature rise
            'renewable_share_global': min(0.8, 0.2 + (year - 2012) * 0.05),  # Growing renewable share
            'carbon_budget_remaining': max(0, 400 - (year - 2012) * 8),  # Remaining carbon budget
            'emissions_reduction_target': max(0, 50 - (year - 2012) * 2)  # Reduction targets
        })
    
    return pd.DataFrame(global_data)

if __name__ == "__main__":
    # Create the carbon emissions dataset
    carbon_dataset = create_carbon_emissions_dataset()
    
    # Save to CSV
    output_file = "carbon_emissions_2012_2024.csv"
    carbon_dataset.to_csv(output_file, index=False)
    print(f"Saved carbon emissions dataset to {output_file}")
    
    # Create global summary
    global_summary = create_global_carbon_summary()
    global_file = "global_carbon_summary_2012_2024.csv"
    global_summary.to_csv(global_file, index=False)
    print(f"Saved global carbon summary to {global_file}")
    
    # Show summary statistics
    print("\nCarbon Emissions Dataset Summary:")
    print(f"Total records: {len(carbon_dataset):,}")
    print(f"Number of countries: {carbon_dataset['country_name'].nunique()}")
    print(f"Date range: {carbon_dataset['date'].min()} to {carbon_dataset['date'].max()}")
    print(f"Total emissions: {carbon_dataset['total_emissions_mt'].sum():,.0f} MT CO2")
    print(f"Average emissions per country per month: {carbon_dataset['total_emissions_mt'].mean():.0f} MT CO2")
    
    # Show top emitters
    print("\nTop 10 emitting countries (average monthly emissions):")
    top_emitters = carbon_dataset.groupby('country_name')['total_emissions_mt'].mean().sort_values(ascending=False).head(10)
    for country, emissions in top_emitters.items():
        print(f"  {country}: {emissions:.0f} MT CO2/month")
    
    # Show global trends
    print("\nGlobal Carbon Emissions Trends:")
    print(f"2012: {global_summary[global_summary['year']==2012]['global_emissions_mt'].iloc[0]:,.0f} MT CO2")
    print(f"2020: {global_summary[global_summary['year']==2020]['global_emissions_mt'].iloc[0]:,.0f} MT CO2 (COVID impact)")
    print(f"2024: {global_summary[global_summary['year']==2024]['global_emissions_mt'].iloc[0]:,.0f} MT CO2")
    
    # Show sector breakdown
    print("\nAverage sector breakdown:")
    sectors = ['energy_sector', 'transport_sector', 'industry_sector', 'residential_sector', 'agriculture_sector']
    for sector in sectors:
        avg_share = (carbon_dataset[sector] / carbon_dataset['total_emissions_mt']).mean() * 100
        print(f"  {sector.replace('_', ' ').title()}: {avg_share:.1f}%")
