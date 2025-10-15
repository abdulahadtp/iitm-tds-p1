import base64
import logging
from typing import List, Dict, Optional
from github import Github, Repository
from github.GithubException import GithubException
from app.config import settings
from app.models import GeneratedFile

logger = logging.getLogger(__name__)

class GitHubService:
    def __init__(self):
        self.github = Github(settings.github_token)
        self.user = self.github.get_user()
        
    def create_repository(self, repo_name: str, task_id: str) -> Repository:
        """Create a new public repository with MIT license"""
        try:
            repo = self.user.create_repo(
                name=repo_name,
                description=f"Generated app for task: {task_id}",
                private=False,
                auto_init=True,
                license_template="mit"
            )
            logger.info(f"Created repository: {repo.html_url}")
            return repo
        except GithubException as e:
            if e.status == 422 and "already exists" in str(e):
                # Repository already exists, get it
                logger.info(f"Repository {repo_name} already exists, using existing repo")
                return self.user.get_repo(repo_name)
            else:
                logger.error(f"Failed to create repository: {e}")
                raise
    
    def get_repository(self, repo_name: str) -> Repository:
        """Get an existing repository"""
        try:
            repo = self.user.get_repo(repo_name)
            logger.info(f"Retrieved repository: {repo.html_url}")
            return repo
        except GithubException as e:
            logger.error(f"Failed to get repository {repo_name}: {e}")
            raise
    
    def push_files(self, repo: Repository, files: List[GeneratedFile]) -> str:
        """Push files to repository and return commit SHA"""
        try:
            commit_sha = None
            
            for file in files:
                # Encode content to base64
                content_bytes = file.content.encode('utf-8')
                content_base64 = base64.b64encode(content_bytes).decode('utf-8')
                
                try:
                    # Create the file
                    result = repo.create_file(
                        path=file.name,
                        message=f"Add {file.name}",
                        content=content_base64
                    )
                    commit_sha = result['commit'].sha
                    logger.info(f"Created file: {file.name}")
                except GithubException as e:
                    if e.status == 422 and "already exists" in str(e):
                        # File already exists, update it instead
                        logger.info(f"File {file.name} already exists, updating...")
                        commit_sha = self._update_file(repo, file.name, file.content)
                    else:
                        logger.error(f"Failed to create file {file.name}: {e}")
                        raise
            
            logger.info(f"Pushed {len(files)} files, latest commit: {commit_sha}")
            return commit_sha
            
        except Exception as e:
            logger.error(f"Failed to push files: {e}")
            raise
    
    def update_files(self, repo: Repository, files: List[GeneratedFile]) -> str:
        """Update existing files in repository and return commit SHA"""
        try:
            commit_sha = None
            
            for file in files:
                commit_sha = self._update_file(repo, file.name, file.content)
                logger.info(f"Updated file: {file.name}")
            
            logger.info(f"Updated {len(files)} files, latest commit: {commit_sha}")
            return commit_sha
            
        except Exception as e:
            logger.error(f"Failed to update files: {e}")
            raise
    
    def _update_file(self, repo: Repository, filepath: str, content: str) -> str:
        """Update a single file and return commit SHA"""
        try:
            # Get existing file to get its SHA
            try:
                file = repo.get_contents(filepath)
                file_sha = file.sha
            except GithubException as e:
                if e.status == 404:
                    # File doesn't exist, create it
                    content_bytes = content.encode('utf-8')
                    content_base64 = base64.b64encode(content_bytes).decode('utf-8')
                    result = repo.create_file(
                        path=filepath,
                        message=f"Add {filepath}",
                        content=content_base64
                    )
                    return result['commit'].sha
                else:
                    raise
            
            # Encode new content
            content_bytes = content.encode('utf-8')
            content_base64 = base64.b64encode(content_bytes).decode('utf-8')
            
            # Update the file
            result = repo.update_file(
                path=filepath,
                message=f"Update {filepath}",
                content=content_base64,
                sha=file_sha
            )
            
            return result['commit'].sha
            
        except Exception as e:
            logger.error(f"Failed to update file {filepath}: {e}")
            raise
    
    def enable_github_pages(self, repo: Repository) -> str:
        """Enable GitHub Pages and return the Pages URL"""
        try:
            # Try to enable GitHub Pages
            try:
                repo.create_pages_site(
                    source={"branch": "main", "path": "/"}
                )
                logger.info("GitHub Pages enabled")
            except GithubException as e:
                if e.status == 409:
                    # Pages already enabled
                    logger.info("GitHub Pages already enabled")
                else:
                    logger.error(f"Failed to enable GitHub Pages: {e}")
                    # Continue anyway, Pages might still work
            
            # Return the expected Pages URL
            pages_url = f"https://{settings.github_username}.github.io/{repo.name}/"
            logger.info(f"GitHub Pages URL: {pages_url}")
            return pages_url
            
        except Exception as e:
            logger.error(f"Failed to enable GitHub Pages: {e}")
            # Return the expected URL anyway
            return f"https://{settings.github_username}.github.io/{repo.name}/"
    
    def get_all_files(self, repo: Repository) -> Dict[str, str]:
        """Get all files from repository"""
        try:
            files = {}
            contents = repo.get_contents("")
            
            for content in contents:
                if content.type == "file":
                    # Decode file content
                    file_content = base64.b64decode(content.content).decode('utf-8')
                    files[content.name] = file_content
                    logger.info(f"Retrieved file: {content.name}")
            
            logger.info(f"Retrieved {len(files)} files from repository")
            return files
            
        except Exception as e:
            logger.error(f"Failed to get files from repository: {e}")
            return {}