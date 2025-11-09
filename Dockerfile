FROM python:3.12-slim AS base

# Prevents Python from writing .pyc files and enables unbuffered logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# System deps for cartopy/pyproj (proj/geos)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    proj-bin proj-data libproj-dev \
    geos-bin libgeos-dev \
    curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first (better caching)
COPY requirements.txt ./
RUN python -m pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY tracker.py enhanced_tracker.py carbon_migration_analysis.py app.py bird_tracking.csv ./
COPY large_bird_tracking_2012_2024.csv ./
COPY ebird_observations_2012_2024.csv ./
COPY birdcast_radar_2013_2024.csv ./
COPY combined_bird_migration_2012_2024.csv ./
COPY carbon_emissions_2012_2024.csv ./
COPY global_carbon_summary_2012_2024.csv ./
COPY templates ./templates
COPY observations ./observations
COPY static ./static

# Default command generates the PDFs into observations/
EXPOSE 8000
CMD ["python", "app.py"]

