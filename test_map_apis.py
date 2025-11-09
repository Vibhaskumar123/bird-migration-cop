#!/usr/bin/env python3
"""
Test script for map API endpoints
"""

import urllib.request
import urllib.error
import json

def test_map_apis():
    """Test the map-related API endpoints"""
    base_url = "http://localhost:8000"
    
    print("🗺️ Testing Map API Endpoints...")
    print("=" * 50)
    
    # Test bird migration points
    try:
        url = f"{base_url}/api/bird-migration-points/2024"
        print(f"Testing: {url}")
        with urllib.request.urlopen(url, timeout=10) as response:
            if response.status == 200:
                data = json.loads(response.read().decode())
                print(f"✅ Bird Migration Points: {response.status}")
                print(f"   Points returned: {len(data.get('points', []))}")
                if data.get('points'):
                    point = data['points'][0]
                    print(f"   Sample point: lat={point.get('lat')}, lon={point.get('lon')}")
            else:
                print(f"❌ Bird Migration Points: {response.status}")
    except Exception as e:
        print(f"❌ Bird Migration Points Error: {e}")
    
    print()
    
    # Test carbon emissions points
    try:
        url = f"{base_url}/api/carbon-emissions-points/2024"
        print(f"Testing: {url}")
        with urllib.request.urlopen(url, timeout=10) as response:
            if response.status == 200:
                data = json.loads(response.read().decode())
                print(f"✅ Carbon Emissions Points: {response.status}")
                print(f"   Points returned: {len(data.get('points', []))}")
                if data.get('points'):
                    point = data['points'][0]
                    print(f"   Sample point: {point.get('country')}, emissions={point.get('total_emissions')}")
            else:
                print(f"❌ Carbon Emissions Points: {response.status}")
    except Exception as e:
        print(f"❌ Carbon Emissions Points Error: {e}")
    
    print()
    
    # Test if map page loads
    try:
        url = f"{base_url}/open-map"
        print(f"Testing: {url}")
        with urllib.request.urlopen(url, timeout=10) as response:
            if response.status == 200:
                print(f"✅ Map Page: {response.status}")
            else:
                print(f"❌ Map Page: {response.status}")
    except Exception as e:
        print(f"❌ Map Page Error: {e}")
    
    print("\n" + "=" * 50)
    print("🔧 Troubleshooting Tips:")
    print("1. Check browser console for JavaScript errors")
    print("2. Verify network connectivity")
    print("3. Check if Leaflet CDN is accessible")
    print("4. Ensure data files are present and readable")

if __name__ == "__main__":
    test_map_apis()
