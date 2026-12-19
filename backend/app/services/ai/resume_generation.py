"""Resume Generation Service - AI-powered tailored resume generation."""

import json
import logging
from typing import Any, Dict, List, Optional

from app.services.ai.ollama_client import get_ollama_client
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


RESUME_GENERATION_PROMPT = """You are an expert resume writer and career coach. Generate a tailored resume for the candidate targeting a specific job.

CRITICAL RULES:
1. ONLY use facts from the candidate's verified profile. NEVER invent or exaggerate.
2. Reorder and rephrase existing content to match the job requirements.
3. Highlight relevant skills and experience for this specific role.
3. Use keywords from the job analysis naturally.
4. Keep all dates, companies, titles, and achievements accurate.

Return ONLY valid JSON matching this exact schema:
{
  "summary": "string - 2-3 sentence professional summary tailored to the job",
  "skills": [
    {"name": "string", "category": "string", "proficiency": "string", "relevance": "high|medium|low"}
  ],
  "experience": [
    {
      "company": "string",
      "title": "string",
      "location": "string",
      "start_date": "YYYY-MM-DD",
      "end_date": "YYYY-MM-DD or null",
      "is_current": boolean,
      "description": "string - tailored to highlight relevance",
      "achievements": ["string - quantified achievements relevant to job"],
      "technologies": ["string"]
    }
  ],
  "education": [
    {
      "institution": "string",
      "degree": "string",
      "field_of_study": "string",
      "location": "string",
      "start_date": "YYYY-MM-DD",
      "end_date": "YYYY-MM-DD or null",
      "grade": "string or null",
      "activities": "string or null"
    }
  ],
  "certifications": [
    {
      "name": "string",
      "issuer": "string",
      "issue_date": "YYYY-MM-DD",
      "expiry_date": "YYYY-MM-DD or null",
      "credential_id": "string or null"
    }
  ],
  "projects": [
    {
      "name": "string",
      "description": "string",
      "url": "string or null",
      "github_url": "string or null",
      "start_date": "YYYY-MM-DD or null",
      "end_date": "YYYY-MM-DD or null",
      "technologies": ["string"],
      "highlights": ["string"]
    }
  ],
  "ats_keywords": ["string"],
  "customization_notes": "string - brief explanation of what was tailored"
}

CANDIDATE MASTER RESUME (verified facts only):
{master_resume_json}

JOB ANALYSIS:
Title: {job_title}
Company: {job_company}
Required Skills: {required_skills_json}
Preferred Skills: {preferred_skills_json}
Responsibilities: {responsibilities_json}
Keywords: {keywords_json}
Culture Signals: {culture_signals_json}

GENERATION INSTRUCTIONS:
1. Summary: Write 2-3 sentences highlighting the candidate's most relevant qualifications for THIS specific role.
2. Skills: Reorder all skills by relevance to the job. Mark relevance as high/medium/low. Include all verified skills.
3. Experience: For each role, tailor the description and achievements to emphasize relevance to the job. Keep all facts accurate.
4. Education: Include all education, order by relevance.
5. Certifications: Include all, order by relevance.
6. Projects: Include relevant projects, emphasize technologies matching job requirements.
7. ATS Keywords: Extract 15-20 keywords from job analysis that appear in candidate's profile.
8. Customization Notes: Briefly explain the key customizations made.

The output must be valid JSON. Do not include any markdown or extra text."""


class ResumeGenerationService:
    """Service for generating tailored resumes using AI."""

    def __init__(self):
        self.client = get_ollama_client()
        self.model = settings.OLLAMA_MODEL

    async def generate(
        self,
        master_resume: Dict[str, Any],
        job_analysis: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Generate a tailored resume for a specific job."""

        # Prepare prompt
        prompt = RESUME_GENERATION_PROMPT.format(
            master_resume_json=json.dumps(master_resume, indent=2),
            job_title=job_analysis.get("title", "") or "Unknown",
            job_company=job_analysis.get("company", "") or "Unknown",
            required_skills_json=json.dumps(job_analysis.get("required_skills", []), indent=2),
            preferred_skills_json=json.dumps(job_analysis.get("preferred_skills", []), indent=2),
            responsibilities_json=json.dumps(job_analysis.get("responsibilities", []), indent=2),
            keywords_json=json.dumps(job_analysis.get("keywords", []), indent=2),
            culture_signals_json=json.dumps(job_analysis.get("culture_signals", {}), indent=2),
        )

        try:
            result = await self.client.generate(
                model=self.model,
                prompt=prompt,
                format="json",
                options={"temperature": 0.3, "top_p": 0.9},
            )

            response_text = result.get("response", "").strip()
            resume = self._parse_json_response(response_text)

            # Add metadata
            resume["model_version"] = self.model
            resume["customization_notes"] = resume.get("customization_notes", "Generated tailored resume")

            logger.info("Resume generation completed", job=job_analysis.get("title"))
            return resume

        except Exception as e:
            logger.error("Resume generation failed", error=str(e))
            raise

    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """Parse JSON from LLM response."""
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass

        import re
        # Try to find JSON block
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                pass

        # Try code block
        code_block_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
        if code_block_match:
            try:
                return json.loads(code_block_match.group(1))
            except json.JSONDecodeError:
                pass

        logger.warning("Failed to parse JSON from resume generation", response=response[:500])
        # Return minimal valid structure
        return {
            "summary": "Experienced professional seeking new opportunities.",
            "skills": [],
            "experience": [],
            "education": [],
            "certifications": [],
            "projects": [],
            "ats_keywords": [],
            "customization_notes": "Failed to generate tailored content - using template",
        }


# Global service instance
_resume_generation_service: Optional[ResumeGenerationService] = None


def get_resume_generation_service() -> ResumeGenerationService:
    """Get or create resume generation service."""
    global _resume_generation_service
    if _resume_generation_service is None:
        _resume_generation_service = ResumeGenerationService()
    return _resume_generation_service