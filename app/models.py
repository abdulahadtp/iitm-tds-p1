from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class Attachment(BaseModel):
    name: str
    url: str  # data URI format

class IncomingRequest(BaseModel):
    email: str
    secret: str
    task: str
    round: int = Field(..., ge=1, le=2)
    nonce: str
    brief: str
    checks: List[str]
    evaluation_url: str
    attachments: List[Attachment] = []

class EvaluationPayload(BaseModel):
    email: str
    task: str
    round: int
    nonce: str
    repo_url: str
    commit_sha: str
    pages_url: str

class GeneratedFile(BaseModel):
    name: str
    content: str

class LLMResponse(BaseModel):
    files: List[GeneratedFile]

class DeploymentResponse(BaseModel):
    status: str
    message: str
    task_id: Optional[str] = None