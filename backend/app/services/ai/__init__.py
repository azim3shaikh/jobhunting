"""AI Services package."""

from app.services.ai.ollama_client import OllamaClient, get_ollama_client, close_ollama_client
from app.services.ai.job_analysis import JobAnalysisService, get_job_analysis_service
from app.services.ai.job_matching import JobMatchingService, get_job_matching_service
from app.services.ai.resume_generation import ResumeGenerationService, get_resume_generation_service

__all__ = [
    "OllamaClient",
    "get_ollama_client",
    "close_ollama_client",
    "JobAnalysisService",
    "get_job_analysis_service",
    "JobMatchingService",
    "get_job_matching_service",
    "ResumeGenerationService",
    "get_resume_generation_service",
]