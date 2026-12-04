from fastapi import FastAPI, UploadFile, File, Form, Depends
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from auth import router as auth_router, get_current_user
from models import User

from resume_optimizer import run_resume_optimization

Base.metadata.create_all(bind=engine)  # creates the users table

app = FastAPI()
app.include_router(auth_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restrict to your React domain in production
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

@app.post("/optimize")
async def optimize_resume(
    target_role: str = Form(...),
    job_description: str = Form(...),
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),  # login required
):

    try:
        return run_resume_optimization(file, target_role, job_description)
    except Exception as e:
        return {"status": "error", "message": str(e)}

    # return run_resume_optimization(file, target_role, job_description)