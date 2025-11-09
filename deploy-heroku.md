# Deploy to Heroku

## Prerequisites
- Heroku CLI installed
- Git repository

## Steps

1. **Login to Heroku:**
   ```bash
   heroku login
   ```

2. **Create Heroku app:**
   ```bash
   heroku create your-bird-migration-app
   ```

3. **Add buildpack for Python:**
   ```bash
   heroku buildpacks:add heroku/python
   ```

4. **Set environment variables:**
   ```bash
   heroku config:set FLASK_SECRET_KEY=your-secret-key-here
   heroku config:set PORT=8000
   ```

5. **Deploy:**
   ```bash
   git add .
   git commit -m "Deploy bird migration app"
   git push heroku main
   ```

6. **Open your app:**
   ```bash
   heroku open
   ```

## Notes
- Heroku will automatically detect the Python app from requirements.txt
- The app will be available at https://your-bird-migration-app.herokuapp.com
- PDFs are generated in memory and served dynamically
