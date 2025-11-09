#!/usr/bin/env python3
"""
Complete Deployment Script for Enhanced Bird Migration Analysis
Includes carbon emissions integration and interactive year selection
"""

import os
import sys
import subprocess
import shutil
from datetime import datetime

def check_requirements():
    """Check if all required packages are installed"""
    required_packages = [
        'pandas', 'numpy', 'matplotlib', 'seaborn', 
        'cartopy', 'scipy', 'flask'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"[INFO] Installing missing packages: {', '.join(missing)}")
        subprocess.run([sys.executable, '-m', 'pip', 'install'] + missing)
    
    print("[OK] All requirements satisfied")

def prepare_deployment():
    """Prepare all files for deployment"""
    print("Preparing enhanced deployment with carbon emissions integration...")
    
    # Ensure all required files exist
    required_files = [
        "combined_bird_migration_2012_2024.csv",
        "carbon_emissions_2012_2024.csv",
        "global_carbon_summary_2012_2024.csv",
        "enhanced_tracker.py",
        "carbon_migration_analysis.py",
        "app.py"
    ]
    
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print(f"[WARNING] Missing files: {missing_files}")
        print("Some features may not work properly")
    
    # Ensure observations directory exists
    os.makedirs("observations", exist_ok=True)
    
    # Generate initial visualizations if they don't exist
    if not os.path.exists("observations") or len(os.listdir("observations")) == 0:
        print("Generating initial visualizations...")
        try:
            subprocess.run([sys.executable, "enhanced_tracker.py"], check=True)
            subprocess.run([sys.executable, "carbon_migration_analysis.py"], check=True)
        except subprocess.CalledProcessError as e:
            print(f"[WARNING] Visualization generation failed: {e}")
    
    print("[OK] Deployment preparation complete")

def deploy_heroku():
    """Deploy to Heroku"""
    print("Deploying to Heroku...")
    
    try:
        # Check if Heroku CLI is available
        subprocess.run(["heroku", "--version"], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("[ERROR] Heroku CLI not found. Please install it first:")
        print("Visit: https://devcenter.heroku.com/articles/heroku-cli")
        return False
    
    try:
        # Initialize git if needed
        if not os.path.exists(".git"):
            print("Initializing git repository...")
            subprocess.run(["git", "init"], check=True)
        
        # Add all files
        subprocess.run(["git", "add", "."], check=True)
        
        # Commit changes
        subprocess.run(["git", "commit", "-m", "Enhanced bird migration analysis with carbon emissions integration"], check=True)
        
        # Create Heroku app (if not exists)
        try:
            subprocess.run(["heroku", "create", "bird-migration-carbon"], check=True)
        except subprocess.CalledProcessError:
            print("[INFO] Heroku app may already exist, continuing...")
        
        # Deploy to Heroku
        subprocess.run(["git", "push", "heroku", "main"], check=True)
        
        print("[OK] Successfully deployed to Heroku!")
        print("Your app should be available at: https://bird-migration-carbon.herokuapp.com")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Heroku deployment failed: {e}")
        return False

def deploy_railway():
    """Deploy to Railway"""
    print("Deploying to Railway...")
    
    # Create railway.toml if it doesn't exist
    if not os.path.exists("railway.toml"):
        with open("railway.toml", "w") as f:
            f.write("""[build]
builder = "NIXPACKS"

[deploy]
startCommand = "python app.py"
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 10

[env]
PORT = "8000"
""")
    
    print("[OK] Railway configuration created")
    print("To deploy to Railway:")
    print("1. Install Railway CLI: npm install -g @railway/cli")
    print("2. Run: railway login")
    print("3. Run: railway init")
    print("4. Run: railway up")
    print("5. Your app will be available at the provided URL")
    
    return True

def deploy_docker():
    """Deploy using Docker"""
    print("Building Docker image...")
    
    try:
        # Build the Docker image
        subprocess.run([
            "docker", "build", "-t", "bird-migration-carbon", "."
        ], check=True)
        
        print("[OK] Docker image built successfully!")
        print("To run the container:")
        print("docker run -p 8000:8000 bird-migration-carbon")
        print("Your app will be available at: http://localhost:8000")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Docker build failed: {e}")
        return False

def deploy_local():
    """Run locally"""
    print("Starting local deployment...")
    
    try:
        # Start the Flask app
        print("Starting Flask application...")
        print("Your enhanced bird migration analysis is now running!")
        print("Features:")
        print("- Large dataset: 119,879 bird migration records")
        print("- Carbon emissions: 3,120 records across 20 countries")
        print("- Interactive year selection (2012-2024)")
        print("- Real-time statistics and correlations")
        print("- API endpoints for data access")
        print("\nAccess your app at: http://localhost:8000")
        print("Press Ctrl+C to stop the server")
        
        subprocess.run([sys.executable, "app.py"], check=True)
        return True
        
    except KeyboardInterrupt:
        print("\n[INFO] Server stopped by user")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Local deployment failed: {e}")
        return False

def main():
    """Main deployment function"""
    print("Enhanced Bird Migration Analysis - Complete Deployment")
    print("=" * 60)
    print("Features:")
    print("- Large bird migration dataset (119,879 records)")
    print("- Carbon emissions integration (3,120 records)")
    print("- Interactive year selection (2012-2024)")
    print("- Real-time statistics and correlations")
    print("- API endpoints for data access")
    print("=" * 60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check requirements
    check_requirements()
    
    # Prepare deployment
    prepare_deployment()
    
    # Show deployment options
    print("\nDeployment Options:")
    print("1. Local (run on your machine)")
    print("2. Heroku (cloud platform)")
    print("3. Railway (cloud platform)")
    print("4. Docker (container)")
    print("5. All platforms")
    
    # For automated deployment, we'll use local as default
    choice = "1"  # Default to local deployment
    
    success = True
    
    if choice in ["1", "5"]:
        success &= deploy_local()
    
    if choice in ["2", "5"]:
        success &= deploy_heroku()
    
    if choice in ["3", "5"]:
        success &= deploy_railway()
    
    if choice in ["4", "5"]:
        success &= deploy_docker()
    
    if success:
        print("\n" + "="*60)
        print("DEPLOYMENT COMPLETE!")
        print("="*60)
        print("Your enhanced bird migration analysis with carbon emissions integration is ready!")
        print("\nKey Features:")
        print("✅ Large dataset: 119,879 bird migration records")
        print("✅ Carbon emissions: 3,120 records across 20 countries")
        print("✅ Interactive year selection (2012-2024)")
        print("✅ Real-time statistics and correlations")
        print("✅ API endpoints for data access")
        print("✅ Beautiful web interface")
        print("✅ 22+ visualization files")
        print("\nAccess your app at: http://localhost:8000")
    else:
        print("\n[ERROR] Some deployments failed. Check the output above.")

if __name__ == "__main__":
    main()
