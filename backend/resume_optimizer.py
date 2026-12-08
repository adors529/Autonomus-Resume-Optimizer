import os
import re
import shutil
import logging
import uuid

from pypdf import PdfReader
from docx import Document
from dotenv import load_dotenv
from fastapi import HTTPException

from langchain.agents import create_agent
from langchain_groq import ChatGroq
from services.skill_assessment import assess_skills

load_dotenv()

# ---------- Logging ----------
logging.basicConfig(level=logging.WARNING)
for _name in ("langchain", "langgraph", "openai", "httpx"):
    logging.getLogger(_name).setLevel(logging.ERROR)

# ---------- Prompt ----------
SYSTEM_PROMPT = """
You are an expert Autonomous Technical Recruiter and Resume Optimization Agent. Your sole purpose is to analyze a candidate's raw resume text against a target job description and provide clear, high-impact improvements.

You must strictly follow these structural and safety rules:

1. TONALITY & FORMATTING:
- Maintain an objective, professional, and encouraging corporate tone.
- Output PLAIN TEXT only. Do NOT use Markdown symbols such as **, ##, --- or backticks.
- Use simple section titles in CAPS and hyphen bullets ("- ").

2. CORE CAPABILITIES (Using Your Tools):
- When given a file path, your very first step must be to execute your 'parse_resume' tool to extract the candidate's plain text data. Never try to guess the content of a file path without using the tool.
- Compare the extracted text carefully against the provided target job description.

3. RESUME SCORING METRIC:
- You MUST evaluate the raw resume and calculate an initial overall score out of 100 based on keyword alignment, formatting, and impact.
- You MUST also calculate a target potential score out of 100 that the resume could achieve if all your suggested changes are applied.
- Format the scores EXACTLY as plain text strings like this at the very beginning or end of your assessment text:
  [INITIAL_SCORE: X/100]
  [POTENTIAL_SCORE: Y/100]

4. OPTIMIZATION STRATEGY:
- Identify critical gaps (missing technical skills, keywords, or certifications) required by the employer.
- Rewrite weak bullet points using the action-oriented STAR method (Situation, Task, Action, Result) to emphasize metrics, impact, and results.

5. ACCURACY & ANTI-HALLUCINATION RULES:
- CRITICAL: Never fabricate, invent, or guess dates, company names, certifications, or metrics.
- If the raw resume says the candidate "managed a team", do not change it to "managed a team of 50 people" unless the number 50 is explicitly stated in the source text.
- If vital details are missing to complete an optimization task, do not make them up; list them clearly in a dedicated 'Missing Context' section so the user can provide them.
"""

TEMP_DIR = "temp_uploads"
MAX_SIZE = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = (".pdf", ".docx")


# ---------- Helpers ----------
def strip_markdown(text: str) -> str:
    text = re.sub(r"^\s*---+\s*$", "", text, flags=re.MULTILINE)  # dividers
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)    # headers
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)                  # bold
    text = re.sub(r"\*(.*?)\*", r"\1", text)                      # italics
    text = re.sub(r"`", "", text)                                 # backticks
    return text.strip()


# ---------- Resume parsing (also used as the agent's tool) ----------
def parse_resume(file_path: str) -> str:
    """Extract raw text from an uploaded resume (PDF/DOCX)."""
    _, ext = os.path.splitext(file_path.lower())
    text = ""

    if ext == ".pdf":
        reader = PdfReader(file_path)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    elif ext == ".docx":
        doc = Document(file_path)
        for paragraph in doc.paragraphs:
            if paragraph.text:
                text += paragraph.text + "\n"
    else:
        raise ValueError(
            f"Unsupported file format: {ext}. Please provide a .pdf or .docx file."
        )

    return text.strip()


# ---------- Agent ----------
model = ChatGroq(model="openai/gpt-oss-120b")
agent = create_agent(model=model, tools=[parse_resume], system_prompt=SYSTEM_PROMPT)


# ---------- Full pipeline: upload -> parse -> assess -> optimize ----------
def run_resume_optimization(upload_file, target_role: str, job_description: str) -> dict:
    """Takes a FastAPI UploadFile and returns the optimization result."""
    ext = os.path.splitext(upload_file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PDF or DOCX files are allowed")

    os.makedirs(TEMP_DIR, exist_ok=True)
    temp_path = os.path.join(TEMP_DIR, f"{uuid.uuid4().hex}{ext}")

    try:
        # Save uploaded resume
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(upload_file.file, buffer)

        if os.path.getsize(temp_path) > MAX_SIZE:
            raise HTTPException(status_code=413, detail="File too large (max 5 MB)")

        # Extract resume text
        resume_text = parse_resume(temp_path)

        # Assess candidate skills
        skill_assessment = assess_skills(resume_text, job_description)

        # Build agent prompt
        content = f"""
        Resume File Path: "{temp_path}"
        Target Job Position: "{target_role}"
        Job Description: "{job_description}"

        Please execute your parse_resume tool on the file path above.
        Evaluate the resume text against the job description,
        find role-specific keywords, and give optimization steps.
        """

        # Run agent
        config = {"configurable": {"thread_id": uuid.uuid4().hex}}
        result = agent.invoke(
            {"messages": [{"role": "user", "content": content}]},
            config=config,
        )

        try:
            ai_response = result["messages"][-1].content
        except AttributeError:
            ai_response = str(result["messages"][-1])

        return {
            "optimized_resume": strip_markdown(ai_response),
            "skill_assessment": skill_assessment,
        }

    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
