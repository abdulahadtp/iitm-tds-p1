import logging
from fastapi import FastAPI, BackgroundTasks, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.config import settings
from app.models import IncomingRequest, DeploymentResponse
from app.services.deployment_service import DeploymentService
from app.utils.helpers import setup_logging, mask_sensitive_data

# Setup logging
setup_logging(settings.log_level)
logger = logging.getLogger(__name__)

# Global deployment service instance
deployment_service = DeploymentService()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    logger.info("Starting LLM Code Deployment API")
    logger.info(f"GitHub Username: {settings.github_username}")
    logger.info(f"LLM Provider: {settings.llm_provider}")
    yield
    logger.info("Shutting down LLM Code Deployment API")

# Create FastAPI app
app = FastAPI(
    title="LLM Code Deployment API",
    description="API for generating and deploying code using LLM to GitHub Pages",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "LLM Code Deployment API",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "github_username": settings.github_username,
        "llm_provider": settings.llm_provider
    }

@app.post("/deploy", response_model=DeploymentResponse)
async def deploy_endpoint(
    request: IncomingRequest,
    background_tasks: BackgroundTasks
):
    """Main deployment endpoint"""
    try:
        # Log request (with masked sensitive data)
        masked_request = mask_sensitive_data(request.model_dump())
        logger.info(f"Received deployment request: {masked_request}")
        
        # 1. Verify secret immediately
        if request.secret != settings.student_secret:
            logger.warning(f"Invalid secret provided for task {request.task}")
            raise HTTPException(status_code=403, detail="Invalid secret")
        
        # 2. Validate round
        if request.round not in [1, 2]:
            logger.warning(f"Invalid round {request.round} for task {request.task}")
            raise HTTPException(status_code=400, detail="Round must be 1 or 2")
        
        # 3. Send immediate 200 response (starts the 10-minute timer)
        logger.info(f"Processing round {request.round} for task {request.task}")
        
        # 4. Queue background processing
        if request.round == 1:
            background_tasks.add_task(
                deployment_service.handle_round1,
                request
            )
        elif request.round == 2:
            background_tasks.add_task(
                deployment_service.handle_round2,
                request
            )
        
        return DeploymentResponse(
            status="accepted",
            message=f"Processing round {request.round} for task {request.task}",
            task_id=request.task
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Deploy endpoint error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/webhook")
async def github_webhook(request: Request):
    """Optional GitHub webhook endpoint"""
    try:
        payload = await request.json()
        logger.info(f"Received GitHub webhook: {payload.get('action', 'unknown')}")
        
        # Process webhook if needed
        # This could be used for additional automation
        
        return {"status": "received"}
        
    except Exception as e:
        logger.error(f"Webhook error: {e}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"detail": "Webhook processing failed"}
        )

@app.get("/status/{task_id}")
async def get_task_status(task_id: str):
    """Get status of a deployment task (optional)"""
    # This could be implemented to track task status
    # For now, just return a simple response
    return {
        "task_id": task_id,
        "status": "processing",
        "message": "Task status tracking not implemented yet"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )