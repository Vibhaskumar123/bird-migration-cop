import requests
import json

def test_api():
    base_url = "http://localhost:8000"
    
    print("Testing AI Forecast APIs...")
    
    # Test basic forecast
    try:
        response = requests.get(f"{base_url}/api/forecast-migration/2026")
        print(f"Basic forecast: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  Predicted lat: {data.get('predicted_centroid', {}).get('lat', 'N/A')}")
            print(f"  Predicted lon: {data.get('predicted_centroid', {}).get('lon', 'N/A')}")
        else:
            print(f"  Error: {response.text}")
    except Exception as e:
        print(f"Basic forecast error: {e}")
    
    # Test advanced forecast
    try:
        response = requests.get(f"{base_url}/api/advanced-forecast/2026")
        print(f"Advanced forecast: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  Species: {data.get('species', 'N/A')}")
            predictions = data.get('predictions', {})
            if 'latitude_mean' in predictions:
                lat_pred = predictions['latitude_mean']
                print(f"  Lat prediction: {lat_pred.get('prediction', 'N/A')} ± {lat_pred.get('uncertainty', 'N/A')}")
        else:
            print(f"  Error: {response.text}")
    except Exception as e:
        print(f"Advanced forecast error: {e}")
    
    # Test species list
    try:
        response = requests.get(f"{base_url}/api/species-list")
        print(f"Species list: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  Available species: {data.get('species', [])}")
        else:
            print(f"  Error: {response.text}")
    except Exception as e:
        print(f"Species list error: {e}")
    
    # Test model performance
    try:
        response = requests.get(f"{base_url}/api/model-performance")
        print(f"Model performance: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  Species count: {data.get('species_count', 'N/A')}")
            print(f"  Total models: {data.get('total_models', 'N/A')}")
        else:
            print(f"  Error: {response.text}")
    except Exception as e:
        print(f"Model performance error: {e}")

if __name__ == "__main__":
    test_api()
