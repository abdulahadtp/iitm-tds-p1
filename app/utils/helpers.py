import logging
import hashlib
from typing import Dict, Any

def setup_logging(log_level: str = "INFO"):
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('app.log')
        ]
    )

def generate_task_hash(brief: str, attachments: list) -> str:
    """Generate a hash for task identification"""
    content = brief + str(len(attachments))
    return hashlib.md5(content.encode()).hexdigest()[:8]

def sanitize_repo_name(name: str) -> str:
    """Sanitize repository name to be GitHub-compatible"""
    # Replace invalid characters with hyphens
    sanitized = "".join(c if c.isalnum() or c in "-_." else "-" for c in name)
    # Remove consecutive hyphens
    while "--" in sanitized:
        sanitized = sanitized.replace("--", "-")
    # Remove leading/trailing hyphens
    sanitized = sanitized.strip("-")
    # Ensure it's not empty and not too long
    if not sanitized:
        sanitized = "generated-app"
    if len(sanitized) > 100:
        sanitized = sanitized[:100].rstrip("-")
    return sanitized

def validate_github_token(token: str) -> bool:
    """Basic validation for GitHub token format"""
    if not token:
        return False
    # GitHub personal access tokens start with 'ghp_' or 'github_pat_'
    return token.startswith(('ghp_', 'github_pat_'))

def mask_sensitive_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Mask sensitive data in logs"""
    masked = data.copy()
    sensitive_keys = ['secret', 'token', 'api_key', 'password']
    
    for key, value in masked.items():
        if any(sensitive in key.lower() for sensitive in sensitive_keys):
            if isinstance(value, str) and len(value) > 8:
                masked[key] = value[:4] + "*" * (len(value) - 8) + value[-4:]
            else:
                masked[key] = "***"
    
    return masked