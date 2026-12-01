import os
import shutil
import logging
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader
from docx import Document
from dotenv import load_dotenv

# LangChain / LangGraph Imports
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from services.skill_assessment import assess_skills

load_dotenv()

SYSTEM_PROMPT = """
You are an expert Autonomous Technical Recruiter and Resume Optimization Agent. Your sole purpose is to analyze a candidate's raw resume text against a target job description and provide clear, high-impact improvements.

You must strictly follow these structural and safety rules:

1. TONALITY & FORMATTING:
- Maintain an objective, professional, and encouraging corporate tone.
- Organize all feedback using clear Markdown sections, headers, and bullet points.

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

# 1. Clean Logging Setup
logging.basicConfig(level=logging.WARNING)
logging.getLogger("langchain").setLevel(logging.ERROR)
logging.getLogger("langgraph").setLevel(logging.ERROR)
logging.getLogger("openai").setLevel(logging.ERROR)
logging.getLogger("httpx").setLevel(logging.ERROR)

app = FastAPI()

# 2. Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*"
    ],  # For production, restrict this to your React domain (e.g., http://localhost:5173)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Define the LLM Model & Parser Tool
model = ChatGroq(model="openai/gpt-oss-120b")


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


# 4. Instantiate the Agent
agent = create_agent(model=model, tools=[parse_resume], system_prompt=SYSTEM_PROMPT)


# 5. Create the API Endpoint for your React Frontend

@app.post("/optimize")
async def optimize_resume(
    target_role: str = Form(...),
    job_description: str = Form(...),
    file: UploadFile = File(...),
):
    temp_dir = "temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    temp_path = os.path.join(temp_dir, file.filename)

    try:
        # Save uploaded resume
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extract resume text
        resume_text = parse_resume(temp_path)

        # Assess candidate skills
        skill_assessment = assess_skills(
            resume_text,
            job_description
        )

        # Build agent prompt
        content = f"""
        Resume File Path: "{temp_path}"
        Target Job Position: "{target_role}"

        Please execute your parse_resume tool on the file path above.
        Evaluate the text, find role-specific keywords,
        and give optimization steps.
        """

        # Run LangChain agent
        config = {"configurable": {"thread_id": "react-session-1"}}

        result = agent.invoke(
            {"messages": [{"role": "user", "content": content}]},
            config=config
        )

        try:
            ai_response = result["messages"][-1].content
        except AttributeError:
            ai_response = str(result["messages"][-1])

        return {
            "optimized_resume": ai_response,
            "skill_assessment": skill_assessment
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}

    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
