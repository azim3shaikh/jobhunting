"""Job Matching Service - AI-powered candidate-job matching."""

import json
import logging
from typing import Any, Dict, List, Optional

from app.services.ai.ollama_client import get_ollama_client
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


JOB_MATCHING_PROMPT = """You are an expert career coach and recruiter. Compare the candidate profile with the job analysis and provide a detailed match assessment.

Return ONLY valid JSON matching this exact schema:
{
  "match_score": 0-100,
  "match_details": {
    "skill_match": 0-100,
    "experience_match": 0-100,
    "location_match": 0-100,
    "salary_match": 0-100,
    "culture_match": 0-100,
    "explanation": "string - detailed reasoning for the match score"
  },
  "skill_gaps": {
    "critical": ["string - missing required skills"],
    "important": ["string - missing preferred skills"],
    "nice_to_have": ["string - missing nice-to-have skills"]
  },
  "strengths": {
    "technical": ["string - matching technical skills"],
    "experience": ["string - relevant experience"],
    "soft_skills": ["string - matching soft skills"],
    "culture": ["string - culture alignment"]
  }
}

CANDIDATE PROFILE:
Name: {candidate_name}
Headline: {candidate_headline}
Location: {candidate_location}
Remote Preference: {candidate_remote_preference}
Salary Expectation: {candidate_salary_min}-{candidate_salary_max} {candidate_salary_currency}
Visa Status: {candidate_visa_status}
Notice Period: {candidate_notice_period} days

Skills:
{skills_text}

Experience:
{experience_text}

Education:
{education_text}

JOB ANALYSIS:
Title: {job_title}
Company: {job_company}
Location: {job_location}
Employment Type: {job_employment_type}
Experience Level: {job_experience_level}
Salary Range: {job_salary_min}-{job_salary_max} {job_salary_currency}
Remote Policy: {job_remote_policy}
Visa Sponsorship: {job_visa_sponsorship}

Required Skills:
{required_skills_text}

Preferred Skills:
{preferred_skills_text}

Responsibilities:
{responsibilities_text}

Culture Signals:
{culture_signals_text}

MATCHING INSTRUCTIONS:
1. Skill Match (30% weight): Compare candidate skills vs required/preferred skills. Consider proficiency levels.
2. Experience Match (25% weight): Compare years, level, and relevance of experience.
3. Location Match (15% weight): Consider remote preference, visa status, and commute.
4. Salary Match (15% weight): Compare expectations with job range.
5. Culture Match (15% weight): Assess values, work style, and team fit.

Be honest and specific. Identify exact skill gaps. Highlight genuine strengths.
The explanation should be 3-5 sentences explaining the overall assessment."""


class JobMatchingService:
    """Service for matching candidates to jobs using AI."""

    def __init__(self):
        self.client = get_ollama_client()
        self.model = settings.OLLAMA_MODEL

    async def match(
        self,
        candidate_profile: Dict[str, Any],
        job_analysis: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Match a candidate to a job and return detailed scoring."""

        # Format candidate skills
        skills = candidate_profile.get("skills", [])
        skills_text = "\n".join([
            f"- {s.get('skill_name', '')} ({s.get('proficiency', 'intermediate')})"
            + (f" - {s.get('years_experience', 0)} years" if s.get('years_experience') else "")
            for s in skills
        ]) or "No skills listed"

        # Format experience
        experience = candidate_profile.get("experience", [])
        experience_text = "\n".join([
            f"- {e.get('title', '')} at {e.get('company', '')} ({e.get('start_date', '')} - {e.get('end_date', '') or 'Present'})"
            + (f": {e.get('description', '')[:200]}" if e.get('description') else "")
            for e in experience
        ]) or "No experience listed"

        # Format education
        education = candidate_profile.get("education", [])
        education_text = "\n".join([
            f"- {e.get('degree', '')} in {e.get('field_of_study', '')} from {e.get('institution', '')}"
            + (f" ({e.get('end_date', '')})" if e.get('end_date') else "")
            for e in education
        ]) or "No education listed"

        # Format job skills
        required_skills = job_analysis.get("required_skills", [])
        required_skills_text = "\n".join([
            f"- {s.get('name', '')} (importance: {s.get('importance', 5)}/10)"
            for s in required_skills
        ]) or "No required skills listed"

        preferred_skills = job_analysis.get("preferred_skills", [])
        preferred_skills_text = "\n".join([
            f"- {s.get('name', '')} (importance: {s.get('importance', 5)}/10)"
            for s in preferred_skills
        ]) or "No preferred skills listed"

        responsibilities = job_analysis.get("responsibilities", [])
        responsibilities_text = "\n".join([f"- {r}" for r in responsibilities]) or "No responsibilities listed"

        culture_signals = job_analysis.get("culture_signals", {})
        culture_signals_text = json.dumps(culture_signals, indent=2) if culture_signals else "No culture signals"

        # Build prompt
        prompt = JOB_MATCHING_PROMPT.format(
            candidate_name=candidate_profile.get("full_name", "Unknown"),
            candidate_headline=candidate_profile.get("headline", "") or "Not specified",
            candidate_location=candidate_profile.get("location", "") or "Not specified",
            candidate_remote_preference=candidate_profile.get("remote_preference", "") or "Not specified",
            candidate_salary_min=candidate_profile.get("salary_expectation_min", 0) or 0,
            candidate_salary_max=candidate_profile.get("salary_expectation_max", 0) or 0,
            candidate_salary_currency=candidate_profile.get("salary_currency", "USD"),
            candidate_visa_status=candidate_profile.get("visa_status", "") or "Not specified",
            candidate_notice_period=candidate_profile.get("notice_period_days", 0) or 0,
            skills_text=skills_text,
            experience_text=experience_text,
            education_text=education_text,
            job_title=job_analysis.get("title", "") or "Unknown",
            job_company=job_analysis.get("company", "") or "Unknown",
            job_location=job_analysis.get("location", "") or "Not specified",
            job_employment_type=job_analysis.get("employment_type", "") or "Not specified",
            job_experience_level=job_analysis.get("experience_level", "") or "Not specified",
            job_salary_min=job_analysis.get("salary_min", 0) or 0,
            job_salary_max=job_analysis.get("salary_max", 0) or 0,
            job_salary_currency=job_analysis.get("salary_currency", "USD"),
            job_remote_policy=job_analysis.get("remote_policy", "") or "Not specified",
            job_visa_sponsorship=job_analysis.get("visa_sponsorship", False),
            required_skills_text=required_skills_text,
            preferred_skills_text=preferred_skills_text,
            responsibilities_text=responsibilities_text,
            culture_signals_text=culture_signals_text,
        )

        try:
            result = await self.client.generate(
                model=self.model,
                prompt=prompt,
                format="json",
                options={"temperature": 0.2, "top_p": 0.9},
            )

            response_text = result.get("response", "").strip()
            match_result = self._parse_json_response(response_text)

            # Add metadata
            match_result["model_version"] = self.model

            logger.info("Job matching completed",
                candidate=candidate_profile.get("full_name"),
                job=job_analysis.get("title"),
                score=match_result.get("match_score"))

            return match_result

        except Exception as e:
            logger.error("Job matching failed", error=str(e))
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

        logger.warning("Failed to parse JSON from matching response", response=response[:500])
        return {
            "match_score": 0,
            "match_details": {
                "skill_match": 0,
                "experience_match": 0,
                "location_match": 0,
                "salary_match": 0,
                "culture_match": 0,
                "explanation": "Failed to generate match analysis",
            },
            "skill_gaps": {"critical": [], "important": [], "nice_to_have": []},
            "strengths": {"technical": [], "experience": [], "soft_skills": [], "culture": []},
        }


# Global service instance
_job_matching_service: Optional[JobMatchingService] = None


def get_job_matching_service() -> JobMatchingService:
    """Get or create job matching service."""
    global _job_matching_service
    if _job_matching_service is None:
        _job_matching_service = JobMatchingService()
    return _job_matching_service