#!/usr/bin/env python3
"""
Deployment Verification Script for Advanced AI Migration Forecast System
"""

import os
import sys
import time
import urllib.request
import urllib.error
import json

def check_file_exists(filepath, description):
    """Check if a file exists"""
    if os.path.exists(filepath):
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} (NOT FOUND)")
        return False

def check_server_endpoint(url, description):
    """Check if a server endpoint is responding"""
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            if response.status == 200:
                print(f"✅ {description}: {url}")
                return True
            else:
                print(f"⚠️ {description}: {url} (Status: {response.status})")
                return False
    except urllib.error.URLError as e:
        print(f"❌ {description}: {url} (Error: {e})")
        return False
    except Exception as e:
        print(f"❌ {description}: {url} (Error: {e})")
        return False

def verify_deployment():
    """Verify the complete deployment"""
    print("🚀 ADVANCED AI MIGRATION FORECAST SYSTEM - DEPLOYMENT VERIFICATION")
    print("=" * 80)
    
    # Check core files
    print("\n📁 CORE FILES:")
    files_ok = True
    files_ok &= check_file_exists("app.py", "Main Flask Application")
    files_ok &= check_file_exists("advanced_forecast_models.py", "Advanced ML Models")
    files_ok &= check_file_exists("templates/index.html", "Main Homepage")
    files_ok &= check_file_exists("templates/forecast.html", "Forecast Page")
    files_ok &= check_file_exists("requirements.txt", "Dependencies")
    
    # Check data files
    print("\n📊 DATA FILES:")
    data_ok = True
    data_ok &= check_file_exists("combined_bird_migration_2012_2024_clean.csv", "Bird Migration Data")
    data_ok &= check_file_exists("carbon_emissions_2012_2024.csv", "Carbon Emissions Data")
    data_ok &= check_file_exists("birdcast_radar_2013_2024.csv", "BirdCast Radar Data")
    data_ok &= check_file_exists("ebird_observations_2012_2024.csv", "eBird Observations")
    
    # Wait for server to start
    print("\n⏳ Waiting for server to start...")
    time.sleep(5)
    
    # Check server endpoints
    print("\n🌐 SERVER ENDPOINTS:")
    base_url = "http://localhost:8000"
    server_ok = True
    
    # Basic endpoints
    server_ok &= check_server_endpoint(f"{base_url}/", "Homepage")
    server_ok &= check_server_endpoint(f"{base_url}/forecast", "Forecast Page")
    server_ok &= check_server_endpoint(f"{base_url}/status", "Status Page")
    
    # API endpoints
    print("\n🤖 AI FORECAST APIs:")
    api_ok = True
    api_ok &= check_server_endpoint(f"{base_url}/api/forecast-migration/2026", "Basic Forecast API")
    api_ok &= check_server_endpoint(f"{base_url}/api/advanced-forecast/2026", "Advanced Forecast API")
    api_ok &= check_server_endpoint(f"{base_url}/api/species-list", "Species List API")
    api_ok &= check_server_endpoint(f"{base_url}/api/model-performance", "Model Performance API")
    
    # Summary
    print("\n" + "=" * 80)
    print("📋 DEPLOYMENT SUMMARY:")
    
    if files_ok:
        print("✅ Core Files: All present")
    else:
        print("❌ Core Files: Some missing")
    
    if data_ok:
        print("✅ Data Files: All present")
    else:
        print("⚠️ Data Files: Some missing (may affect functionality)")
    
    if server_ok:
        print("✅ Server: Running and responding")
    else:
        print("❌ Server: Not responding or errors")
    
    if api_ok:
        print("✅ AI APIs: All endpoints responding")
    else:
        print("⚠️ AI APIs: Some endpoints not responding")
    
    overall_status = files_ok and server_ok
    
    if overall_status:
        print("\n🎉 DEPLOYMENT SUCCESSFUL!")
        print("🌐 Access your app at: http://localhost:8000/")
        print("🤖 AI Forecast at: http://localhost:8000/forecast")
        print("\n🔧 FEATURES AVAILABLE:")
        print("  • Basic & Advanced AI forecasting with uncertainty bands")
        print("  • Species-specific modeling")
        print("  • Ensemble models (Random Forest + Gradient Boosting)")
        print("  • 20+ ecological variables (habitat, climate, food)")
        print("  • Time series cross-validation")
        print("  • 95% confidence intervals")
        print("  • Interactive forecast visualization")
    else:
        print("\n⚠️ DEPLOYMENT ISSUES DETECTED")
        print("Some components may not be working correctly.")
        print("Check the error messages above for details.")
    
    return overall_status

if __name__ == "__main__":
    success = verify_deployment()
    sys.exit(0 if success else 1)
