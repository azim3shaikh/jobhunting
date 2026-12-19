"""Job Analysis Service - AI-powered job description analysis."""

import json
import logging
from typing import Any, Dict, List, Optional
from uuid import UUID

from app.services.ai.ollama_client import get_ollama_client
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


JOB_ANALYSIS_PROMPT = """You are an expert job description analyzer. Analyze the following job posting and extract structured information.

Return ONLY valid JSON matching this exact schema:
{
  "title": "string",
  "company": "string",
  "location": "string",
  "employment_type": "full-time|part-time|contract|internship|freelance",
  "experience_level": "entry|mid|senior|lead|principal|executive",
  "salary_min": integer or null,
  "salary_max": integer or null,
  "salary_currency": "string (e.g., USD, EUR)",
  "remote_policy": "remote|hybrid|onsite|flexible",
  "visa_sponsorship": boolean,
  "required_skills": [
    {"name": "string", "importance": 1-10, "evidence": "string from job description"}
  ],
  "preferred_skills": [
    {"name": "string", "importance": 1-10}
  ],
  "nice_to_have_skills": ["string"],
  "responsibilities": ["string"],
  "benefits": ["string"],
  "culture_signals": {
    "values": ["string"],
    "team_structure": "string",
    "work_life_balance_indicators": ["string"],
    "growth_opportunities": ["string"]
  },
  "keywords": ["string"],
  "confidence_score": 0.0-1.0
}

Job Posting:
Title: {title}
Company: {company}
Location: {location}
Description: {description}

Analyze carefully. Only include information explicitly stated or strongly implied. Use null for unknown values."""


class JobAnalysisService:
    """Service for analyzing job descriptions using AI."""

    def __init__(self):
        self.client = get_ollama_client()
        self.model = settings.OLLAMA_MODEL

    async def analyze(self, title: str, company: str, location: str, description: str) -> Dict[str, Any]:
        """Analyze a job description and return structured data."""
        prompt = JOB_ANALYSIS_PROMPT.format(
            title=title,
            company=company,
            location=location or "Not specified",
            description=description[:8000],  # Limit description length
        )

        try:
            result = await self.client.generate(
                model=self.model,
                prompt=prompt,
                format="json",
                options={"temperature": 0.1, "top_p": 0.9},
            )

            # Parse the response
            response_text = result.get("response", "").strip()

            # Try to extract JSON from response
            analysis = self._parse_json_response(response_text)

            # Add metadata
            analysis["model_version"] = self.model
            analysis["raw_response"] = {"response": response_text, "raw": result}

            logger.info("Job analysis completed", title=title, company=company)
            return analysis

        except Exception as e:
            logger.error("Job analysis failed", title=title, company=company, error=str(e))
            raise

    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """Parse JSON from LLM response, handling common issues."""
        # Try direct parse
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass

        # Try to find JSON block
        import re
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

        # Try to find code block
        code_block_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
        if code_block_match:
            try:
                return json.loads(code_block_match.group(1))
            except json.JSONDecodeError:
                pass

        # If all fails, return minimal structure
        logger.warning("Failed to parse JSON from LLM response", response=response[:500])
        return {
            "title": None,
            "company": None,
            "location": None,
            "employment_type": None,
            "experience_level": None,
            "salary_min": None,
            "salary_max": None,
            "salary_currency": "USD",
            "remote_policy": None,
            "visa_sponsorship": None,
            "required_skills": [],
            "preferred_skills": [],
            "nice_to_have_skills": [],
            "responsibilities": [],
            "benefits": [],
            "culture_signals": {},
            "keywords": [],
            "confidence_score": 0.0,
        }

    async def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text."""
        return await self.client.embeddings(
            model=settings.OLLAMA_EMBED_MODEL,
            prompt=text[:2000],  # Limit for embedding
        )


# Global service instance
_job_analysis_service: Optional[JobAnalysisService] = None


def get_job_analysis_service() -> JobAnalysisService:
    """Get or create job analysis service."""
    global _job_analysis_service
    if _job_analysis_service is None:
        _job_analysis_service = JobAnalysisService()
    return _job_analysis_service