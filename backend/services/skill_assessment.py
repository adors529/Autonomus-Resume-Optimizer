from pydantic import BaseModel, Field
from typing import List, Literal
from groq import Groq
import os
import json

from dotenv import load_dotenv

load_dotenv()


# Pydantic Models


class SkillEvidence(BaseModel):
    skill: str

    status: Literal["demonstrated", "mentioned_only", "no_evidence"]

    evidence: str = Field(
        description="Relevant resume excerpt supporting the assessment"
    )

    explanation: str


class SkillAssessment(BaseModel):
    overall_summary: str

    demonstrated_skills: List[str]

    mentioned_only_skills: List[str]

    missing_skills: List[str]

    skill_details: List[SkillEvidence]


# Assessment Function


def assess_skills(resume_text: str, job_description: str):

    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    prompt = f"""
    You are an experienced technical recruiter.

    Compare the candidate's resume with the job description.

    Return ONLY valid JSON with EXACTLY these five top-level fields:

    {{
        "overall_summary": "Short assessment of the candidate",
        "demonstrated_skills": ["Python", "FastAPI"],
        "mentioned_only_skills": [],
        "missing_skills": ["AWS", "Docker", "React"],
        "skill_details": [
            {{
                "skill": "Python",
                "status": "demonstrated",
                "evidence": "Built a resume optimizer using Python",
                "explanation": "The resume provides project evidence"
            }},
            {{
                "skill": "AWS",
                "status": "no_evidence",
                "evidence": "",
                "explanation": "No AWS experience found in the resume"
            }}
        ]
    }}

    RULES:
    1. skill_details MUST be a LIST, not a dictionary.
    2. Every skill_details item must contain all four fields.
    3. Status must be demonstrated, mentioned_only or no_evidence.
    4. Include all five top-level fields.
    5. Assess only skills required in the job description.
    6. Never invent evidence.
    7. Keep all skill lists consistent with skill_details.
    8. Return valid JSON only.

    RESUME:
    {resume_text}

    JOB DESCRIPTION:
    {job_description}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )

    result = json.loads(response.choices[0].message.content)

    validated_result = SkillAssessment(**result)

    return validated_result.model_dump()


# Testing the Function

if __name__ == "__main__":

    resume = """
    Python developer.
    Built a resume optimizer using Python and FastAPI.
    Worked with SQL and Streamlit.
    """

    job_description = """
    Looking for a Python developer with Python, FastAPI,
    SQL, AWS, Docker and React experience.
    """

    result = assess_skills(resume, job_description)

    print(json.dumps(result, indent=4))
