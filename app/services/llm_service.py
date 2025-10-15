import json
import logging
from typing import List, Dict, Any
import httpx
from app.config import settings
from app.models import Attachment, GeneratedFile

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self):
        self.api_token = settings.llm_api_key
        self.base_url = "https://aipipe.org/openrouter/v1/responses"
        self.model = "openai/gpt-4.1-nano"
    
    async def generate_initial_app(self, brief: str, attachments: List[Attachment], checks: List[str]) -> List[GeneratedFile]:
        """Generate initial application code for Round 1"""
        try:
            # Prepare attachment details
            attachment_details = ""
            if attachments:
                attachment_details = "\n".join([
                    f"- {att.name}: {att.url[:100]}..." for att in attachments
                ])
            else:
                attachment_details = "No attachments provided"
            
            # Create the prompt
            prompt = f"""Create a complete, production-ready web application based on this brief:

BRIEF: {brief}

ATTACHMENTS: {attachment_details}

EVALUATION CRITERIA:
{chr(10).join(f'- {check}' for check in checks)}

Requirements:
1. Single-page application (HTML/CSS/JS) - no build tools
2. All code in one HTML file OR separate HTML/CSS/JS files
3. Use CDN for libraries (Bootstrap, marked.js, etc.)
4. Must work on GitHub Pages
5. Handle edge cases and errors gracefully
6. Clean, commented, professional code
7. Include proper error handling and user feedback
8. Make it responsive and modern-looking

Generate:
1. index.html (main file)
2. styles.css (if needed)
3. script.js (if needed)
4. README.md (professional documentation)

Output as JSON:
{{
  "files": [
    {{"name": "index.html", "content": "..."}},
    {{"name": "README.md", "content": "..."}}
  ]
}}

Ensure the JSON is valid and properly escaped."""
            
            # Prepare messages for AIPipe API
            messages = [
                {"role": "system", "content": "You are an expert web developer. Generate clean, professional, working code that meets all requirements. Always output valid JSON."},
                {"role": "user", "content": prompt}
            ]
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.base_url,
                    headers={
                        "Authorization": f"Bearer {self.api_token}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": messages,
                        "temperature": 0.1,
                        "max_tokens": 4000
                    }
                )
                response.raise_for_status()
                result = response.json()
            
            content = result["choices"][0]["message"]["content"].strip()
            
            # Parse JSON response
            try:
                # Remove any markdown code blocks if present
                if content.startswith("```json"):
                    content = content[7:]
                if content.endswith("```"):
                    content = content[:-3]
                
                parsed_response = json.loads(content)
                files = [GeneratedFile(**file_data) for file_data in parsed_response["files"]]
                
                logger.info(f"Generated {len(files)} files for initial app")
                return files
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse LLM JSON response: {e}")
                # Fallback: create a simple HTML file
                return self._create_fallback_app(brief)
                
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            return self._create_fallback_app(brief)
    
    async def generate_modified_app(self, brief: str, existing_code: Dict[str, str], attachments: List[Attachment]) -> List[GeneratedFile]:
        """Generate modified application code for Round 2"""
        try:
            # Prepare existing code context
            code_context = "\n".join([
                f"=== {filename} ===\n{content}\n" 
                for filename, content in existing_code.items()
            ])
            
            # Prepare attachment details
            attachment_details = ""
            if attachments:
                attachment_details = "\n".join([
                    f"- {att.name}: {att.url[:100]}..." for att in attachments
                ])
            else:
                attachment_details = "No new attachments provided"
            
            prompt = f"""Modify the existing web application based on this new brief:

NEW REQUIREMENTS: {brief}

NEW ATTACHMENTS: {attachment_details}

EXISTING CODE:
{code_context}

Instructions:
1. Modify the existing code to meet the new requirements
2. Keep the same file structure unless absolutely necessary to change
3. Maintain existing functionality while adding new features
4. Update README.md to reflect changes
5. Ensure all code remains compatible with GitHub Pages
6. Add proper error handling for new features

Output as JSON:
{{
  "files": [
    {{"name": "index.html", "content": "..."}},
    {{"name": "README.md", "content": "..."}}
  ]
}}

Ensure the JSON is valid and properly escaped."""
            
            # Prepare messages for AIPipe API
            messages = [
                {"role": "system", "content": "You are an expert web developer. Modify existing code to meet new requirements while maintaining quality and functionality. Always output valid JSON."},
                {"role": "user", "content": prompt}
            ]
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.base_url,
                    headers={
                        "Authorization": f"Bearer {self.api_token}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": messages,
                        "temperature": 0.1,
                        "max_tokens": 4000
                    }
                )
                response.raise_for_status()
                result = response.json()
            
            content = result["choices"][0]["message"]["content"].strip()
            
            # Parse JSON response
            try:
                # Remove any markdown code blocks if present
                if content.startswith("```json"):
                    content = content[7:]
                if content.endswith("```"):
                    content = content[:-3]
                
                parsed_response = json.loads(content)
                files = [GeneratedFile(**file_data) for file_data in parsed_response["files"]]
                
                logger.info(f"Generated {len(files)} modified files")
                return files
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse LLM JSON response: {e}")
                # Return existing files as fallback
                return [GeneratedFile(name=name, content=content) for name, content in existing_code.items()]
                
        except Exception as e:
            logger.error(f"LLM modification failed: {e}")
            # Return existing files as fallback
            return [GeneratedFile(name=name, content=content) for name, content in existing_code.items()]
    
    def _create_fallback_app(self, brief: str) -> List[GeneratedFile]:
        """Create a simple fallback application when LLM fails"""
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Generated App</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <div class="container mt-5">
        <div class="row justify-content-center">
            <div class="col-md-8">
                <div class="card">
                    <div class="card-header">
                        <h1 class="card-title">Generated Application</h1>
                    </div>
                    <div class="card-body">
                        <p class="card-text">This application was generated based on the following brief:</p>
                        <blockquote class="blockquote">
                            <p>{brief}</p>
                        </blockquote>
                        <p class="text-muted">This is a fallback implementation. The full application will be generated shortly.</p>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>"""
        
        readme_content = f"""# Generated Application

## Description
This application was generated based on the following brief:

> {brief}

## Setup
1. Clone this repository
2. Open `index.html` in a web browser
3. The application should work directly without any build process

## Usage
This is a web application that runs entirely in the browser.

## License
MIT License
"""
        
        return [
            GeneratedFile(name="index.html", content=html_content),
            GeneratedFile(name="README.md", content=readme_content)
        ]