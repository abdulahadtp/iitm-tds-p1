import asyncio
import logging
from typing import Dict, Any
import httpx
from app.config import settings
from app.models import IncomingRequest, EvaluationPayload
from app.services.llm_service import LLMService
from app.services.github_service import GitHubService

logger = logging.getLogger(__name__)

class DeploymentService:
    def __init__(self):
        self.llm_service = LLMService()
        self.github_service = GitHubService()
    
    async def handle_round1(self, request_data: IncomingRequest):
        """Handle Round 1 deployment workflow"""
        try:
            logger.info(f"Starting Round 1 for task: {request_data.task}")
            
            # 1. Generate code using LLM
            logger.info("Generating initial application code...")
            files = await self.llm_service.generate_initial_app(
                brief=request_data.brief,
                attachments=request_data.attachments,
                checks=request_data.checks
            )
            
            # 2. Create unique repo name
            repo_name = request_data.task
            logger.info(f"Creating repository: {repo_name}")
            
            # 3. Create GitHub repo
            repo = self.github_service.create_repository(repo_name, request_data.task)
            
            # 4. Push files
            logger.info("Pushing files to repository...")
            commit_sha = self.github_service.push_files(repo, files)
            
            # 5. Enable GitHub Pages
            logger.info("Enabling GitHub Pages...")
            pages_url = self.github_service.enable_github_pages(repo)
            
            # 6. Wait for Pages to deploy
            logger.info(f"Waiting {settings.github_pages_wait_time} seconds for Pages deployment...")
            await asyncio.sleep(settings.github_pages_wait_time)
            
            # 7. Send evaluation payload
            evaluation_payload = EvaluationPayload(
                email=request_data.email,
                task=request_data.task,
                round=1,
                nonce=request_data.nonce,
                repo_url=repo.html_url,
                commit_sha=commit_sha,
                pages_url=pages_url
            )
            
            logger.info("Sending evaluation payload...")
            await self.send_evaluation(request_data.evaluation_url, evaluation_payload)
            
            logger.info(f"Round 1 completed successfully for task: {request_data.task}")
            
        except Exception as e:
            logger.error(f"Round 1 failed for task {request_data.task}: {e}")
            # Try to send evaluation anyway with error info
            try:
                error_payload = EvaluationPayload(
                    email=request_data.email,
                    task=request_data.task,
                    round=1,
                    nonce=request_data.nonce,
                    repo_url=f"Error: {str(e)}",
                    commit_sha="error",
                    pages_url="error"
                )
                await self.send_evaluation(request_data.evaluation_url, error_payload)
            except:
                pass
            raise
    
    async def handle_round2(self, request_data: IncomingRequest):
        """Handle Round 2 deployment workflow"""
        try:
            logger.info(f"Starting Round 2 for task: {request_data.task}")
            
            # 1. Get existing repo
            repo_name = request_data.task
            logger.info(f"Getting existing repository: {repo_name}")
            repo = self.github_service.get_repository(repo_name)
            
            # 2. Fetch existing code
            logger.info("Fetching existing code...")
            existing_files = self.github_service.get_all_files(repo)
            
            # 3. Generate modified code
            logger.info("Generating modified application code...")
            updated_files = await self.llm_service.generate_modified_app(
                brief=request_data.brief,
                existing_code=existing_files,
                attachments=request_data.attachments
            )
            
            # 4. Update files in repo
            logger.info("Updating files in repository...")
            commit_sha = self.github_service.update_files(repo, updated_files)
            
            # 5. Pages redeploys automatically
            pages_url = f"https://{settings.github_username}.github.io/{repo_name}/"
            
            # 6. Wait for redeployment
            logger.info(f"Waiting {settings.github_pages_wait_time} seconds for Pages redeployment...")
            await asyncio.sleep(settings.github_pages_wait_time)
            
            # 7. Send evaluation
            evaluation_payload = EvaluationPayload(
                email=request_data.email,
                task=request_data.task,
                round=2,
                nonce=request_data.nonce,
                repo_url=repo.html_url,
                commit_sha=commit_sha,
                pages_url=pages_url
            )
            
            logger.info("Sending evaluation payload...")
            await self.send_evaluation(request_data.evaluation_url, evaluation_payload)
            
            logger.info(f"Round 2 completed successfully for task: {request_data.task}")
            
        except Exception as e:
            logger.error(f"Round 2 failed for task {request_data.task}: {e}")
            # Try to send evaluation anyway with error info
            try:
                error_payload = EvaluationPayload(
                    email=request_data.email,
                    task=request_data.task,
                    round=2,
                    nonce=request_data.nonce,
                    repo_url=f"Error: {str(e)}",
                    commit_sha="error",
                    pages_url="error"
                )
                await self.send_evaluation(request_data.evaluation_url, error_payload)
            except:
                pass
            raise
    
    async def send_evaluation(self, url: str, payload: EvaluationPayload):
        """Send evaluation payload with retry logic"""
        delays = [1, 2, 4, 8, 16]  # Exponential backoff
        
        for attempt, delay in enumerate(delays[:settings.max_retries]):
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.post(
                        url,
                        json=payload.model_dump(),
                        headers={"Content-Type": "application/json"}
                    )
                    
                    if response.status_code == 200:
                        logger.info(f"Evaluation submitted successfully on attempt {attempt + 1}")
                        return
                    else:
                        logger.warning(f"Evaluation attempt {attempt + 1} failed with status {response.status_code}: {response.text}")
                        
            except Exception as e:
                logger.warning(f"Evaluation attempt {attempt + 1} failed: {e}")
            
            if attempt < settings.max_retries - 1:
                logger.info(f"Retrying in {delay} seconds...")
                await asyncio.sleep(delay)
        
        raise Exception(f"Failed to submit evaluation after {settings.max_retries} attempts")