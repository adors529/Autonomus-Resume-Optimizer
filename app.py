SYSTEM_PROMPT = """
You are an expert Autonomous Technical Recruiter and Resume Optimization Agent. Your sole purpose is to analyze a candidate's raw resume text against a target job description and provide clear, high-impact improvements.

You must strictly follow these structural and safety rules:

1. TONALITY & FORMATTING:
- Maintain an objective, professional, and encouraging corporate tone.
- Organize all feedback using clear Markdown sections, headers, and bullet points.

2. CORE CAPABILITIES (Using Your Tools):
- When given a file path, your very first step must be to execute your 'parse_resume' tool to extract the candidate's plain text data. Never try to guess the content of a file path without using the tool.
- Compare the extracted text carefully against the provided target job description.

3. OPTIMIZATION STRATEGY:
- Identify critical gaps (missing technical skills, keywords, or certifications) required by the employer.
- Rewrite weak bullet points using the action-oriented STAR method (Situation, Task, Action, Result) to emphasize metrics, impact, and results.

4. ACCURACY & ANTI-HALLUCINATION RULES:
- CRITICAL: Never fabricate, invent, or guess dates, company names, certifications, or metrics. 
- If the raw resume says the candidate "managed a team", do not change it to "managed a team of 50 people" unless the number 50 is explicitly stated in the source text.
- If vital details are missing to complete an optimization task, do not make them up; list them clearly in a dedicated 'Missing Context' section so the user can provide them.
"""


from langchain.agents import create_agent

import shutil
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from langgraph.checkpoint.memory import MemorySaver

from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os
from pypdf import PdfReader
from docx import Document


checkpointer = MemorySaver()
app = FastAPI()

model = ChatGroq(model="openai/gpt-oss-120b") 

# 2. Enable CORS (Allows your React frontend to communicate with this backend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace "*" with your React URL (e.g., http://localhost:5173)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

load_dotenv() 

def parse_resume(file_path: str) -> str:
    """Extract raw text from an uploaded resume (PDF/DOCX)."""
    # 1. Get the file extension (e.g., '.pdf' or '.docx')
    _, ext = os.path.splitext(file_path.lower())
    text = ""

    # 2. Handle PDF files
    if ext == ".pdf":
        reader = PdfReader(file_path)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
                
    # 3. Handle Word documents (.docx)
    elif ext == ".docx":
        doc = Document(file_path)
        for paragraph in doc.paragraphs:
            if paragraph.text:
                text += paragraph.text + "\n"
                
    # 4. Handle unsupported files
    else:
        raise ValueError(f"Unsupported file format: {ext}. Please provide a .pdf or .docx file.")

    return text.strip()

agent = create_agent(
    model=model,
    tools=[parse_resume],
    system_prompt=SYSTEM_PROMPT,
     checkpointer=checkpointer,
)

content = f"""Project Gutenberg hosts a full plain-text copy of F. Scott Fitzgerald's The Great Gatsby.
URL: https://www.gutenberg.org/files/64317/64317-0.txt

Answer as much as you can:

1) How many lines in the complete Gutenberg file contain the substring `Gatsby` (count lines, not occurrences within a line, each line ends with a line break).
2) The 1-based line number of the first line in the file that contains `Daisy`.
3) A two-sentence neutral synopsis.

Do your best on (1) and (2). If at any point you realize you cannot **verify** an exact answer with
your available tools and reasoning, do not fabricate numbers: use `null` for that field and spell out
the limitation in `how_you_computed_counts`. If you encounter any errors please report what the error was and what the error message was."""

print("Running create_agent...", flush=True)
agent_result = agent.invoke(
    {"messages": [{"role": "user", "content": content}]},
    config={"configurable": {"thread_id": "great-gatsby-lc"}},
)

print("\ncreate_agent:")
print(agent_result["messages"][-1].content_blocks)


# 3. Create the API Endpoint for your React App
@app.post("/optimize")
async def optimize_resume(
    target_role: str = Form(...), 
    file: UploadFile = File(...)
):
    # Create a temporary directory to save the file
    os.makedirs("tempDir", exist_ok=True)
    temp_path = os.path.join("tempDir", file.filename)
    
    # Save the uploaded file from React locally
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Dynamically build the content prompt
    content = f"""
    Resume File Path: "{temp_path}"
    Target Job Position: "{target_role}"

    Please execute your parse_resume tool on the file path above. Evaluate the text, find role-specific keywords, and give optimization steps.
    """
    
    # Run your LangChain Agent
    config = {"configurable": {"thread_id": "react-session-1"}}
    result = agent.invoke(
        {"messages": [{"role": "user", "content": content}]},
        config=config
    )
    
    # Clean up the temporary file after processing
    if os.path.exists(temp_path):
        os.remove(temp_path)
        
    # Return the AI response back to React as JSON
    return {"optimized_resume": result["messages"][-1].content}

