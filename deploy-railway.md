# Deploy to Railway

## Prerequisites
- Railway CLI installed
- GitHub repository

## Steps

1. **Login to Railway:**
   ```bash
   railway login
   ```

2. **Create new project:**
   ```bash
   railway new
   ```

3. **Link to your repository:**
   ```bash
   railway link
   ```

4. **Set environment variables:**
   ```bash
   railway variables set FLASK_SECRET_KEY=your-secret-key-here
   railway variables set PORT=8000
   ```

5. **Deploy:**
   ```bash
   railway up
   ```

6. **Open your app:**
   ```bash
   railway open
   ```

## Railway Configuration
Create `railway.toml`:
```toml
[build]
builder = "NIXPACKS"

[deploy]
startCommand = "python app.py"
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 10
```

## Notes
- Railway automatically detects Python apps
- Your app will get a custom domain like https://your-project.up.railway.app
- Free tier includes 500 hours of usage per month
