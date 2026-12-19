"""Services package."""

from app.services.ai.ollama_client import get_ollama_client, close_ollama_client
from app.services.ai.job_analysis import get_job_analysis_service
from app.services.ai.job_matching import get_job_matching_service
from app.services.ai.resume_generation import get_resume_generation_service

__all__ = [
    "get_ollama_client",
    "close_ollama_client",
    "get_job_analysis_service",
    "get_job_matching_service",
    "get_resume_generation_service",
]