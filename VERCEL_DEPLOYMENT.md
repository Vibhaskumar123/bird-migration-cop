# Vercel Deployment Guide

## Important Notes

⚠️ **Data Files**: Your CSV data files are very large (combined ~50MB+). Vercel has deployment size limits:
- Free tier: 100MB total deployment size
- Pro tier: 250MB total deployment size

The `.vercelignore` file excludes CSV files from deployment. You'll need to:
1. **Option A**: Host data files externally (AWS S3, Google Cloud Storage, etc.) and load them via URL
2. **Option B**: Use a database service (PostgreSQL, MongoDB) to store the data
3. **Option C**: Reduce dataset size for demo purposes

## Deployment Steps

### 1. Install Vercel CLI
```bash
npm install -g vercel
```

### 2. Login to Vercel
```bash
vercel login
```

### 3. Deploy
From your project directory:
```bash
vercel
```

Follow the prompts:
- Set up and deploy? **Y**
- Which scope? Select your account
- Link to existing project? **N** (for first deployment)
- What's your project's name? **bird-migration-cop** (or your preferred name)
- In which directory is your code located? **./**
- Want to override settings? **N**

### 4. Production Deployment
After testing the preview deployment:
```bash
vercel --prod
```

## Environment Variables

If you need to set environment variables:
```bash
vercel env add FLASK_SECRET_KEY
```

Or set them in the Vercel dashboard: Project Settings → Environment Variables

## Data Loading Solutions

### Option 1: External Storage (Recommended)
Upload your CSV files to a cloud storage service and modify the app to load from URLs:

```python
import pandas as pd

# Load from URL
df = pd.read_csv('https://your-storage-url.com/data.csv')
```

### Option 2: Use Vercel Blob Storage
Vercel offers blob storage for large files:
https://vercel.com/docs/storage/vercel-blob

### Option 3: Database
Convert CSV data to a database:
- Vercel Postgres
- MongoDB Atlas
- Supabase

## Troubleshooting

### Build Fails
- Check build logs in Vercel dashboard
- Ensure all dependencies are in requirements.txt
- Verify Python version compatibility

### App Doesn't Start
- Check that `app.py` exports the Flask `app` object
- Verify routes in `vercel.json` are correct

### Data Not Loading
- Remember: CSV files are excluded from deployment
- Implement one of the data loading solutions above

## Alternative: Use Vercel with Smaller Dataset

For demo purposes, you can create a smaller dataset:
1. Sample your CSV files (e.g., 1000 rows)
2. Remove them from `.vercelignore`
3. Deploy with the smaller files

## Post-Deployment

After successful deployment, you'll receive a URL like:
`https://bird-migration-cop.vercel.app`

You can also set up a custom domain in the Vercel dashboard.
