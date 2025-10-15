# LLM Code Deployment API

A FastAPI application that receives task briefs, uses LLM to generate code, deploys to GitHub Pages, and handles updates - all within 10 minutes per round.

## Features

- ✅ **FastAPI Server** with `/deploy` and `/health` endpoints
- ✅ **Secret Verification** for security
- ✅ **Async Background Processing** to meet 10-minute deadline
- ✅ **LLM Code Generation** with optimized prompts (OpenAI GPT-4)
- ✅ **GitHub Repository Creation** with MIT license
- ✅ **GitHub Pages Deployment** with automatic enabling
- ✅ **File Updates** for Round 2 modifications
- ✅ **Evaluation API Submission** with retry logic
- ✅ **Comprehensive Error Handling** and logging

## Project Structure

```
llm-code-deployment/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app
│   ├── config.py            # Environment variables
│   ├── models.py            # Pydantic models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── llm_service.py   # LLM API integration
│   │   ├── github_service.py # GitHub API integration
│   │   └── deployment_service.py # Main orchestration
│   └── utils/
│       ├── __init__.py
│       └── helpers.py        # Utility functions
├── .env                     # Environment variables (not in git)
├── .env.example            # Environment variables template
├── .gitignore
├── requirements.txt
├── README.md
└── Dockerfile              # For Hugging Face Spaces
```

## Setup

### 1. Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
STUDENT_SECRET=your_secret_from_google_form
GITHUB_TOKEN=github_pat_xxxxxxxxxxxxx
LLM_API_KEY=your_openai_api_key
LLM_PROVIDER=openai
GITHUB_USERNAME=your_github_username
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Locally

```bash
# Development mode
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or using Python
python -m app.main
```

The API will be available at `http://localhost:8000`

## API Endpoints

### POST /deploy

Main deployment endpoint that accepts task briefs and processes them.

**Request Body:**
```json
{
  "email": "student@example.com",
  "secret": "your_secret",
  "task": "captcha-solver-abc123",
  "round": 1,
  "nonce": "unique-nonce",
  "brief": "Create a captcha solver that handles ?url=https://.../image.png",
  "checks": [
    "Repo has MIT license",
    "README.md is professional",
    "Page displays captcha URL passed at ?url=..."
  ],
  "evaluation_url": "https://example.com/notify",
  "attachments": [
    {
      "name": "sample.png",
      "url": "data:image/png;base64,iVBORw..."
    }
  ]
}
```

**Response:**
```json
{
  "status": "accepted",
  "message": "Processing round 1 for task captcha-solver-abc123",
  "task_id": "captcha-solver-abc123"
}
```

### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "github_username": "your_username",
  "llm_provider": "openai"
}
```

## Workflow

### Round 1
1. Receive and validate request
2. Generate initial application code using LLM
3. Create GitHub repository with MIT license
4. Push generated files to repository
5. Enable GitHub Pages
6. Wait for deployment
7. Submit evaluation payload

### Round 2
1. Receive and validate request
2. Fetch existing code from repository
3. Generate modified code using LLM
4. Update files in repository
5. Wait for Pages redeployment
6. Submit evaluation payload

## Deployment

### Hugging Face Spaces

1. Create a new Space on Hugging Face
2. Choose "Docker" as the SDK
3. Upload your code
4. Add environment variables in Settings
5. The Space will automatically deploy

### Local Testing

```bash
# Test the health endpoint
curl http://localhost:8000/health

# Test deployment endpoint
curl -X POST http://localhost:8000/deploy \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "secret": "your_secret",
    "task": "test-task-001",
    "round": 1,
    "nonce": "test-nonce-123",
    "brief": "Create a simple Hello World page with Bootstrap",
    "checks": ["Page displays Hello World", "Bootstrap is loaded"],
    "evaluation_url": "https://webhook.site/your-test-url",
    "attachments": []
  }'
```

## Configuration

### Environment Variables

- `STUDENT_SECRET`: Your secret from the Google Form submission
- `GITHUB_TOKEN`: GitHub Personal Access Token with repo and pages permissions
- `LLM_API_KEY`: OpenAI API key
- `LLM_PROVIDER`: LLM provider (currently supports "openai")
- `GITHUB_USERNAME`: Your GitHub username
- `LOG_LEVEL`: Logging level (default: "INFO")
- `MAX_RETRIES`: Maximum retries for evaluation submission (default: 5)
- `GITHUB_PAGES_WAIT_TIME`: Wait time for Pages deployment in seconds (default: 30)

### GitHub Token Setup

1. Go to GitHub Settings > Developer settings > Personal access tokens
2. Generate a new token with these permissions:
   - `repo` (Full control of private repositories)
   - `pages` (GitHub Pages)
3. Copy the token and add it to your `.env` file

### OpenAI API Setup

1. Go to https://platform.openai.com/api-keys
2. Create a new API key
3. Copy the key and add it to your `.env` file

## Error Handling

The application includes comprehensive error handling:

- **Network failures**: Automatic retry with exponential backoff
- **GitHub API rate limits**: Proper error messages and retry logic
- **LLM API timeouts**: Fallback to simple HTML generation
- **Invalid attachments**: Graceful handling and logging
- **Repository conflicts**: Automatic handling of existing repositories

## Logging

Logs are written to both console and `app.log` file. Sensitive data (tokens, secrets) are automatically masked in logs.

## Security

- Environment variables are used for all sensitive data
- Secrets are validated before processing
- Sensitive data is masked in logs
- No secrets are committed to git history

## License

MIT License - see the generated repositories for individual licenses.

## Troubleshooting

### Common Issues

1. **GitHub API Rate Limits**
   - Use a personal access token, not basic auth
   - Ensure token has correct permissions

2. **LLM Generation Fails**
   - Check API key validity
   - Monitor API usage limits
   - Fallback HTML will be generated

3. **GitHub Pages Not Deploying**
   - Check repository settings
   - Ensure Pages is enabled
   - Wait longer for deployment

4. **Evaluation Submission Fails**
   - Check evaluation URL validity
   - Monitor network connectivity
   - Retry logic will attempt multiple times

### Debug Mode

Set `LOG_LEVEL=DEBUG` in your `.env` file for detailed logging.

## Support

For issues and questions, check the application logs first. Most problems are logged with detailed error messages.