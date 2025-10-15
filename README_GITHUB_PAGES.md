# Deploying LLM Code Deployment API to GitHub Pages

This guide explains how to deploy the FastAPI application to GitHub Pages with GitHub Actions.

## Important Note

⚠️ **GitHub Pages Limitation**: GitHub Pages only serves static files (HTML, CSS, JS). It cannot run Python/FastAPI applications directly. 

For a **working FastAPI deployment**, consider these alternatives:
1. **Render** (Free tier available)
2. **Railway** (Free tier available) 
3. **Fly.io** (Free tier available)
4. **Heroku** (Paid)
5. **Vercel** (Serverless functions)
6. **Netlify** (Serverless functions)

## GitHub Pages Setup (Static Documentation Only)

If you want to use GitHub Pages for project documentation:

### 1. Repository Setup

```bash
# Create a new repository on GitHub
# Clone it locally
git clone https://github.com/abdulahadtp/llm-code-deployment.git
cd llm-code-deployment

# Copy your project files
cp -r "d:/IITM/TDS/Project 1/llm-code-deployment/"* .
```

### 2. Configure Repository Secrets

Go to your GitHub repository → Settings → Secrets and variables → Actions

Add these secrets:
- `STUDENT_SECRET`: `abdulahadtp2000`
- `GITHUB_TOKEN`: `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`
- `LLM_API_KEY`: `eyJhbGciOiJIUzI1NiJ9.eyJlbWFpbCI6IjIyZjIwMDA2NDdAZHMuc3R1ZHkuaWl0bS5hYy5pbiJ9.waYMdL3ejW_Ad0UXWN9dHKwaU5lGaJZM8rU85Rs7PrU`
- `LLM_PROVIDER`: `openai`
- `GITHUB_USERNAME`: `abdulahadtp`

### 3. Enable GitHub Pages

1. Go to repository Settings → Pages
2. Source: "Deploy from a branch"
3. Branch: `gh-pages`
4. Folder: `/ (root)`

### 4. Deploy

```bash
git add .
git commit -m "Initial commit with GitHub Actions"
git push origin main
```

The GitHub Action will automatically:
- Build the project
- Create a static documentation page
- Deploy to GitHub Pages

## 🚀 Recommended: Deploy to Render (Free)

For a **working API deployment**, use Render:

### 1. Create Render Account
- Go to [render.com](https://render.com)
- Sign up with your GitHub account

### 2. Create Web Service
1. Click "New" → "Web Service"
2. Connect your GitHub repository
3. Configure:
   - **Name**: `llm-code-deployment`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### 3. Add Environment Variables
In Render dashboard, add:
- `STUDENT_SECRET`: `abdulahadtp2000`
- `GITHUB_TOKEN`: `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`
- `LLM_API_KEY`: `eyJhbGciOiJIUzI1NiJ9.eyJlbWFpbCI6IjIyZjIwMDA2NDdAZHMuc3R1ZHkuaWl0bS5hYy5pbiJ9.waYMdL3ejW_Ad0UXWN9dHKwaU5lGaJZM8rU85Rs7PrU`
- `LLM_PROVIDER`: `openai`
- `GITHUB_USERNAME`: `abdulahadtp`

### 4. Deploy
Render will automatically deploy your app. You'll get a URL like:
`https://llm-code-deployment.onrender.com`

## 🚀 Alternative: Deploy to Railway

### 1. Create Railway Account
- Go to [railway.app](https://railway.app)
- Sign up with GitHub

### 2. Deploy
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and deploy
railway login
railway init
railway up
```

### 3. Add Environment Variables
In Railway dashboard, add the same environment variables as above.

## Testing Your Deployed API

Once deployed on Render/Railway, test with:

```bash
# Health check
curl https://your-app-url.onrender.com/health

# Deploy request
curl -X POST "https://your-app-url.onrender.com/deploy" \
  -H "Content-Type: application/json" \
  -d '{
    "secret": "abdulahadtp2000",
    "github_repo": "test-calculator",
    "task": "Create a simple calculator with HTML, CSS, and JavaScript",
    "round": 1
  }'
```

## Summary

- **GitHub Pages**: Only for static documentation (not functional API)
- **Render/Railway**: For working FastAPI deployment (recommended)
- **Local Development**: Use `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

Choose the deployment method that best fits your needs! 🚀