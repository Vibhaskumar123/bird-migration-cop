# Bird Migration Deployment Script
Param(
    [string]$Environment = "local",
    [switch]$Build,
    [switch]$Run,
    [switch]$Stop,
    [switch]$Clean
)

$ErrorActionPreference = 'Stop'

Write-Host "Bird Migration Deployment Script" -ForegroundColor Cyan
Write-Host "Environment: $Environment" -ForegroundColor Yellow

function Show-Help {
    Write-Host @"
Usage: .\deploy.ps1 [options]

Options:
  -Environment <env>  Deployment environment (local, docker, cloud) [default: local]
  -Build             Build Docker image
  -Run               Run the application
  -Stop              Stop running containers
  -Clean             Clean up containers and images

Examples:
  .\deploy.ps1 -Environment local -Run
  .\deploy.ps1 -Build -Run
  .\deploy.ps1 -Stop -Clean
"@
}

function Deploy-Local {
    Write-Host "Deploying locally..." -ForegroundColor Green
    
    # Check if virtual environment exists
    if (-not (Test-Path ".venv")) {
        Write-Host "Creating virtual environment..." -ForegroundColor Yellow
        py -3 -m venv .venv
    }
    
    $python = Join-Path ".venv" "Scripts/python.exe"
    
    Write-Host "Installing/updating dependencies..." -ForegroundColor Yellow
    & $python -m pip install --upgrade pip
    & $python -m pip install -r requirements.txt
    
    Write-Host "Generating PDFs..." -ForegroundColor Yellow
    & $python tracker.py
    
    Write-Host "Starting Flask application..." -ForegroundColor Yellow
    Write-Host "Application will be available at: http://localhost:8000" -ForegroundColor Green
    & $python app.py
}

function Deploy-Docker {
    if ($Build) {
        Write-Host "Building Docker image..." -ForegroundColor Yellow
        docker build -t bird-migration .
    }
    
    if ($Run) {
        Write-Host "Starting with Docker Compose..." -ForegroundColor Yellow
        docker-compose up -d
        Write-Host "Application available at: http://localhost:8000" -ForegroundColor Green
        Write-Host "View logs: docker-compose logs -f" -ForegroundColor Cyan
    }
    
    if ($Stop) {
        Write-Host "Stopping containers..." -ForegroundColor Yellow
        docker-compose down
    }
    
    if ($Clean) {
        Write-Host "Cleaning up..." -ForegroundColor Yellow
        docker-compose down -v
        docker image rm bird-migration 2>$null
        docker system prune -f
    }
}

function Deploy-Cloud {
    Write-Host "Cloud deployment options:" -ForegroundColor Cyan
    Write-Host "1. Heroku: See deploy-heroku.md"
    Write-Host "2. Railway: See deploy-railway.md" 
    Write-Host "3. DigitalOcean: See deploy-digitalocean.md"
    Write-Host "4. AWS: See deploy-aws.md"
}

# Main execution
switch ($Environment.ToLower()) {
    "local" { Deploy-Local }
    "docker" { Deploy-Docker }
    "cloud" { Deploy-Cloud }
    default { 
        Write-Host "Invalid environment. Use: local, docker, or cloud" -ForegroundColor Red
        Show-Help
    }
}
