# Deployment Instructions

## ⚠️ Vercel Deployment Issue

**Vercel is NOT suitable for this application** due to:
- 250MB serverless function size limit
- Your app with numpy, pandas, scipy, scikit-learn exceeds this limit
- Scientific Python stack is too large for Vercel's serverless architecture

## ✅ Recommended: Railway Deployment

Railway supports larger Python applications and is perfect for your Flask app.

### Option 1: Deploy via Railway CLI (Fastest)

1. **Login to Railway**
   ```bash
   railway login
   ```
   This will open your browser for authentication.

2. **Initialize Project**
   ```bash
   railway init
   ```
   - Enter a project name (e.g., "bird-migration-cop")

3. **Deploy**
   ```bash
   railway up
   ```
   This will:
   - Upload your code
   - Install dependencies from requirements.txt
   - Start the Flask app
   - Provide you with a deployment URL

4. **View Deployment**
   ```bash
   railway open
   ```

### Option 2: Deploy via GitHub (Recommended for Production)

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

2. **Connect to Railway**
   - Go to https://railway.app
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository
   - Railway will auto-detect the configuration from `railway.toml`

3. **Configure Environment Variables** (if needed)
   - In Railway dashboard, go to Variables
   - Add: `FLASK_SECRET_KEY=<your-secret-key>`

4. **Deploy**
   - Railway will automatically deploy
   - You'll get a public URL like: `https://bird-migration-cop.up.railway.app`

### Option 3: Alternative Platforms

If Railway doesn't work, try these alternatives:

#### **Render.com**
- Free tier available
- Supports Python apps
- Good for scientific computing

#### **Fly.io**
- Free tier available
- Docker-based deployment
- Your Dockerfile is already configured

#### **Heroku**
- Your Procfile is already configured
- Note: No longer has a free tier

## Data Files Consideration

⚠️ **Important**: Your CSV files are very large (~50MB+). Consider:

1. **Store in Cloud Storage**
   - AWS S3
   - Google Cloud Storage
   - Railway Volumes (for Railway deployment)

2. **Use a Database**
   - Railway Postgres (free tier available)
   - Convert CSV to database tables

3. **For Demo**: Include smaller sample datasets

## Environment Variables

Set these in your deployment platform:
- `FLASK_SECRET_KEY`: A secure random string
- `PORT`: Usually auto-set by the platform

## Post-Deployment

After deployment:
1. Test all routes
2. Check logs for errors
3. Monitor performance
4. Set up custom domain (optional)

## Troubleshooting

### Build Fails
- Check build logs in Railway dashboard
- Verify all dependencies are in requirements.txt
- Ensure Python version compatibility

### App Crashes
- Check application logs
- Verify data files are accessible
- Check memory usage

### Slow Performance
- Consider upgrading to paid tier
- Optimize data loading
- Add caching

## Quick Deploy Commands

```bash
# Railway (Recommended)
railway login
railway init
railway up

# Or via GitHub
git push origin main
# (Then connect via Railway dashboard)
```

## Support

- Railway Docs: https://docs.railway.app
- Railway Discord: https://discord.gg/railway
