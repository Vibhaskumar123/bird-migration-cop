
from flask import Flask, jsonify
import pandas as pd
import os

app = Flask(__name__)

@app.route('/')
def index():
    return """
    <html>
    <head><title>Test Server</title></head>
    <body style="font-family: Arial; padding: 20px; background: #1a1a1a; color: #fff;">
        <h1>🧪 Test Server</h1>
        <h2>API Endpoints:</h2>
        <ul>
            <li><a href="/test/carbon" style="color: #4CAF50;">Test Carbon Data</a></li>
            <li><a href="/test/bird" style="color: #2196F3;">Test Bird Data</a></li>
            <li><a href="/test/files" style="color: #FF9800;">List CSV Files</a></li>
        </ul>
    </body>
    </html>
    """

@app.route('/test/files')
def route_test_files():
    """List all CSV files in directory"""
    files = {}
    for file in os.listdir('.'):
        if file.endswith('.csv'):
            size = os.path.getsize(file)
            files[file] = {
                'size_mb': round(size / (1024*1024), 2),
                'exists': True
            }
    
    return jsonify({
        'current_directory': os.getcwd(),
        'csv_files': files,
        'total_files': len(files)
    })

@app.route('/test/carbon')
def route_test_carbon():
    """Test loading carbon emissions data"""
    try:
        carbon_file = "carbon_emissions_2012_2024.csv"
        
        if not os.path.exists(carbon_file):
            return jsonify({
                'status': 'error',
                'message': f'File not found: {carbon_file}',
                'current_dir': os.getcwd()
            })
        
        # Load data
        df = pd.read_csv(carbon_file)
        
        # Get sample data for 2024
        df_2024 = df[df['year'] == 2024]
        
        result = {
            'status': 'success',
            'file': carbon_file,
            'total_records': len(df),
            'columns': list(df.columns),
            'years': sorted(df['year'].unique().tolist()),
            'countries': df['country_name'].nunique(),
            'records_2024': len(df_2024),
            'sample_2024': df_2024.head(3).to_dict('records') if len(df_2024) > 0 else []
        }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'type': type(e).__name__
        })

@app.route('/test/bird')
def route_test_bird():
    """Test loading bird migration data"""
    try:
        bird_files = [
            "combined_bird_migration_2012_2024_clean.csv",
            "combined_bird_migration_2012_2024.csv",
            "bird_tracking.csv"
        ]
        
        for bird_file in bird_files:
            if os.path.exists(bird_file):
                # Load just first 1000 rows for testing
                df = pd.read_csv(bird_file, nrows=1000)
                
                result = {
                    'status': 'success',
                    'file': bird_file,
                    'sample_records': len(df),
                    'columns': list(df.columns),
                    'sample_data': df.head(3).to_dict('records')
                }
                
                # Try to get full count
                try:
                    df_full = pd.read_csv(bird_file)
                    result['total_records'] = len(df_full)
                except:
                    result['total_records'] = 'Unable to count (file too large)'
                
                return jsonify(result)
        
        return jsonify({
            'status': 'error',
            'message': 'No bird migration file found',
            'searched_files': bird_files,
            'current_dir': os.getcwd()
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e),
            'type': type(e).__name__
        })

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🧪 TEST SERVER")
    print("="*60)
    print("Starting on http://localhost:5000")
    print("="*60 + "\n")
    app.run(debug=True, port=5000)
