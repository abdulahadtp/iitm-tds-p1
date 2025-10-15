# Deploying to Hugging Face Spaces

This guide explains how to deploy the LLM Code Deployment application to Hugging Face Spaces.

## Prerequisites

1. A Hugging Face account
2. Git installed on your machine
3. Your environment variables ready

## Deployment Steps

### 1. Create a New Space

1. Go to [Hugging Face Spaces](https://huggingface.co/spaces)
2. Click "Create new Space"
3. Choose:
   - **Space name**: `llm-code-deployment` (or your preferred name)
   - **License**: MIT
   - **Space SDK**: Docker
   - **Visibility**: Public or Private (your choice)

### 2. Clone and Setup

```bash
# Clone your new space
git clone https://huggingface.co/spaces/YOUR_USERNAME/llm-code-deployment
cd llm-code-deployment

# Copy all files from this project
cp -r /path/to/this/project/* .
```

### 3. Configure Environment Variables

In your Hugging Face Space settings:

1. Go to your Space → Settings → Variables and secrets
2. Add the following secrets:
   - `STUDENT_SECRET`: Your student secret
   - `GITHUB_TOKEN`: Your GitHub personal access token
   - `LLM_API_KEY`: Your LLM API key
   - `LLM_PROVIDER`: `openai` or `gemini`
   - `GITHUB_USERNAME`: Your GitHub username

### 4. Deploy

```bash
# Add all files
git add .
git commit -m "Initial deployment"
git push
```

### 5. Access Your Application

Once deployed, your application will be available at:
`https://YOUR_USERNAME-llm-code-deployment.hf.space`

## API Endpoints

- **Health Check**: `GET /health`
- **Deploy**: `POST /deploy`

## Testing the Deployment

You can test your deployed application using curl:

```bash
curl -X POST "https://YOUR_USERNAME-llm-code-deployment.hf.space/deploy" \
  -H "Content-Type: application/json" \
  -d '{
    "secret": "your_student_secret",
    "github_repo": "test-repo",
    "task": "Create a simple calculator",
    "round": 1
  }'
```

## Troubleshooting

1. **Build Failures**: Check the build logs in your Space
2. **Environment Variables**: Ensure all required secrets are set
3. **API Limits**: Monitor your LLM API usage
4. **GitHub Permissions**: Verify your GitHub token has the required permissions

## Security Notes

- Never commit your `.env` file
- Use Hugging Face Spaces secrets for sensitive data
- Regularly rotate your API keys
- Monitor your application logs for any issues