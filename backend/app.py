import os

from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from auth import router as auth_router, get_current_user
from models import User

from resume_optimizer import run_resume_optimization

Base.metadata.create_all(bind=engine)  # creates the users table

app = FastAPI()
app.include_router(auth_router)

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173").rstrip("/")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/")
def health():
    return {"status": "ok"}


@app.post("/optimize")
async def optimize_resume(
    target_role: str = Form(...),
    job_description: str = Form(...),
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),  # login required
):
    try:
        return run_resume_optimization(file, target_role, job_description)
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "message": str(e)}
