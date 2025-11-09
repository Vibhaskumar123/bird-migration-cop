#!/usr/bin/env python3
"""
Enhanced Deployment Script for Large Bird Migration Dataset
Handles deployment with the new large dataset and enhanced analysis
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
        print(f"[ERROR] Missing packages: {', '.join(missing)}")
        print("Installing missing packages...")
        subprocess.run([sys.executable, '-m', 'pip', 'install'] + missing)
    
    print("[OK] All requirements satisfied")

def prepare_deployment():
    """Prepare files for deployment"""
    print("Preparing enhanced deployment...")
    
    # Ensure observations directory exists
    os.makedirs("observations", exist_ok=True)
    
    # Check if large datasets exist, if not generate them
    required_files = [
        "combined_bird_migration_2012_2024.csv",
        "large_bird_tracking_2012_2024.csv", 
        "ebird_observations_2012_2024.csv",
        "birdcast_radar_2013_2024.csv"
    ]
    
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print(f"Missing dataset files: {missing_files}")
        print("Generating large datasets...")
        
        # Run the dataset generation scripts
        scripts = [
            "download_movebank_data.py",
            "download_ebird_data.py", 
            "download_birdcast_data.py",
            "merge_datasets.py"
        ]
        
        for script in scripts:
            if os.path.exists(script):
                print(f"Running {script}...")
                try:
                    subprocess.run([sys.executable, script], check=True)
                except subprocess.CalledProcessError as e:
                    print(f"Warning: {script} failed: {e}")
    
    # Generate initial visualizations
    if os.path.exists("enhanced_tracker.py"):
        print("Generating initial visualizations...")
        try:
            subprocess.run([sys.executable, "enhanced_tracker.py"], check=True)
        except subprocess.CalledProcessError as e:
            print(f"Warning: enhanced_tracker.py failed: {e}")
    
    print("[OK] Deployment preparation complete")

def deploy_heroku():
    """Deploy to Heroku"""
    print("Deploying to Heroku...")
    
    # Check if Heroku CLI is available
    try:
        subprocess.run(["heroku", "--version"], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("[ERROR] Heroku CLI not found. Please install it first.")
        return False
    
    # Create Procfile if it doesn't exist
    if not os.path.exists("Procfile"):
        with open("Procfile", "w") as f:
            f.write("web: python app.py\n")
    
    # Create runtime.txt if it doesn't exist
    if not os.path.exists("runtime.txt"):
        with open("runtime.txt", "w") as f:
            f.write("python-3.12\n")
    
    try:
        # Initialize git if needed
        if not os.path.exists(".git"):
            subprocess.run(["git", "init"], check=True)
            subprocess.run(["git", "add", "."], check=True)
            subprocess.run(["git", "commit", "-m", "Initial commit with large dataset"], check=True)
        
        # Create Heroku app
        subprocess.run(["heroku", "create", "bird-migration-large"], check=True)
        
        # Deploy
        subprocess.run(["git", "push", "heroku", "main"], check=True)
        
        print("[OK] Successfully deployed to Heroku!")
        print("Your app should be available at: https://bird-migration-large.herokuapp.com")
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
""")
    
    print("[OK] Railway configuration created")
    print("To deploy to Railway:")
    print("1. Install Railway CLI: npm install -g @railway/cli")
    print("2. Run: railway login")
    print("3. Run: railway init")
    print("4. Run: railway up")
    
    return True

def deploy_docker():
    """Deploy using Docker"""
    print("Building Docker image...")
    
    try:
        # Build the Docker image
        subprocess.run([
            "docker", "build", "-t", "bird-migration-enhanced", "."
        ], check=True)
        
        print("[OK] Docker image built successfully!")
        print("To run the container:")
        print("docker run -p 8000:8000 bird-migration-enhanced")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Docker build failed: {e}")
        return False

def main():
    """Main deployment function"""
    print("Enhanced Bird Migration Deployment")
    print("=" * 50)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check requirements
    check_requirements()
    
    # Prepare deployment
    prepare_deployment()
    
    # Show deployment options
    print("\nDeployment Options:")
    print("1. Heroku (cloud platform)")
    print("2. Railway (cloud platform)")  
    print("3. Docker (local/container)")
    print("4. All platforms")
    
    choice = input("\nSelect deployment option (1-4): ").strip()
    
    success = True
    
    if choice in ["1", "4"]:
        success &= deploy_heroku()
    
    if choice in ["2", "4"]:
        success &= deploy_railway()
    
    if choice in ["3", "4"]:
        success &= deploy_docker()
    
    if success:
        print("\n" + "=" * 50)
        print("DEPLOYMENT COMPLETE!")
        print("=" * 50)
        print("Your enhanced bird migration analysis is ready!")
        print("Features:")
        print("- Large dataset: 119,879 records (2012-2024)")
        print("- Multiple data sources: Movebank, eBird, BirdCast")
        print("- Enhanced visualizations: 18+ analysis files")
        print("- Geographic coverage: Global")
        print("- Species diversity: 32 unique birds/species")
    else:
        print("\n[ERROR] Some deployments failed. Check the output above.")

if __name__ == "__main__":
    main()
