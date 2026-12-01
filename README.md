# AI Resume Optimizer

An AI-powered application that analyzes resumes against job descriptions and provides personalized recommendations to improve resume relevance and highlight skill gaps.

## Overview

Finding the right job is not just about having the required skills. It is also about presenting your experience in a way that aligns with the job requirements.

**AI Resume Optimizer** helps candidates understand how well their resumes match a target role. It extracts information from uploaded resumes, compares the candidate's skills with a given job description, and generates AI-driven recommendations for improvement.

The application also provides a structured skill assessment that identifies demonstrated skills, skills mentioned without supporting evidence, and missing skills.

## Key Features

- **Resume Parsing:** Extracts text from PDF and DOCX resume files.
- **AI-Powered Resume Analysis:** Uses a Large Language Model (LLM) to analyze resume content against a target job description.
- **Skill Gap Assessment:** Identifies demonstrated, mentioned-only, and missing skills.
- **Resume Scoring:** Generates an initial resume score and a potential score based on suggested improvements.
- **Personalized Recommendations:** Provides actionable suggestions to improve resume content and job alignment.
- **Structured Output:** Uses Pydantic models to validate skill assessment results.

## How It Works

The application follows a simple workflow:

1. **Upload Resume:** The candidate uploads a resume in PDF or DOCX format.
2. **Provide Job Details:** The candidate enters the target job role and job description.
3. **Extract Resume Content:** The backend extracts text from the uploaded document.
4. **Analyze Skills:** The skill assessment module compares the extracted resume content with the job requirements.
5. **AI-Powered Evaluation:** The LLM analyzes the resume and generates optimization recommendations.
6. **View Results:** The application returns the resume assessment, skill gaps, scores, and improvement suggestions.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core backend development |
| FastAPI | Backend API development |
| LangChain | AI agent orchestration |
| Groq API | LLM inference |
| Pydantic | Structured data validation |
| PyPDF | PDF text extraction |
| python-docx | DOCX text extraction |
| React | Frontend development |
| Streamlit | Alternative application interface |
| dotenv | Environment variable management |

## Project Structure

```text
AI-Resume-Optimizer/
│
├── backend/
│   ├── app.py
│   ├── services/
│   │   └── skill_assessment.py
│   └── requirements.txt
│
├── frontend/
│   └── React application files
│
├── tests/
│
├── .env.example
├── .gitignore
└── README.md
```

*Note: The structure above represents the intended repository organization.*

## Getting Started

Follow these instructions to run the project locally.

### Prerequisites

- Python 3.10 or later (adjust to your tested version)
- Node.js and npm
- A Groq API key

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Resume-Optimizer.git

cd AI-Resume-Optimizer
```

### 2. Set Up the Backend

```bash
cd backend

python -m venv .venv
```

Activate the virtual environment.

**Windows:**

```bash
.venv\Scripts\activate
```

**macOS/Linux:**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file inside the backend directory:

```env
GROQ_API_KEY=your_groq_api_key
```

Replace the placeholder with your actual API key.

Never commit your `.env` file to GitHub.

### 4. Start the Backend

```bash
uvicorn app:app --reload
```

The FastAPI server should be available at:

```text
http://127.0.0.1:8000
```

### 5. Start the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local frontend URL displayed in your terminal.

*Make sure the frontend API URL and backend CORS settings match your local configuration.*

## Example Use Case

Imagine a candidate applying for a Python Developer position.

The job description requires:

- Python
- FastAPI
- SQL
- AWS
- Docker

The candidate uploads a resume containing Python, FastAPI, and SQL experience.

The application can identify:

- **Demonstrated skills:** Python, FastAPI, SQL
- **Missing skills:** AWS, Docker

It then provides recommendations based on the resume and job requirements.

## Future Improvements

Potential enhancements for future versions include:

- Retrieval-Augmented Generation (RAG) for retrieving relevant career and job-related information.
- Integration with vector databases for semantic search.
- More detailed resume formatting analysis.
- Support for additional document formats.
- Automated resume rewriting and downloadable optimized resumes.
- Unit and integration testing.

## Project Objective

This project was developed to explore practical applications of Generative AI, LLM integration, backend development, and structured data validation in solving a real-world career-related problem.

## Disclaimer

The scores and recommendations generated by the application are AI-based assessments and should be treated as guidance rather than guarantees of job selection or ATS performance.
