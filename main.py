from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
import requests

from database import SessionLocal, engine, Base
from models import User, JobApplication
from auth import hash_password, verify_password, create_token
from ai_engine import recommend_jobs

# -----------------------
# CREATE TABLES
# -----------------------
Base.metadata.create_all(bind=engine)

app = FastAPI()

# -----------------------
# CORS (Allow Frontend)
# -----------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------
# DATABASE SESSION
# -----------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------
# REQUEST MODELS
# -----------------------
class SignupRequest(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class ApplyRequest(BaseModel):
    user_id: int
    title: str
    company: str
    link: str


class AIRequest(BaseModel):
    resume_text: str


# -----------------------
# HOME
# -----------------------
@app.get("/")
def home():
    return {"message": "AI Job Scraper Backend Running"}


# -----------------------
# USER SIGNUP
# -----------------------
from pydantic import BaseModel

class SignupRequest(BaseModel):
    name: str
    email: str
    password: str


@app.post("/signup")
def signup(user: SignupRequest, db: Session = Depends(get_db)):

    try:

        existing_user = db.query(User).filter(User.email == user.email).first()

        if existing_user:
            return {"error": "User already exists"}

        new_user = User(
            name=user.name,
            email=user.email,
            password=hash_password(user.password)
        )

        db.add(new_user)
        db.commit()

        return {"message": "Account created successfully"}

    except Exception as e:
        return {"error": str(e)}


# -----------------------
# USER LOGIN
# -----------------------
@app.post("/login")
def login(user: LoginRequest, db: Session = Depends(get_db)):

    db_user = db.query(User).filter(User.email == user.email).first()

    if not db_user:
        return {"error": "User not found"}

    if not verify_password(user.password, db_user.password):
        return {"error": "Invalid password"}

    token = create_token({"user_id": db_user.id})

    return {"access_token": token}


# -----------------------
# JOB SEARCH
# -----------------------
@app.get("/jobs")
def get_jobs(keyword: str = ""):

    url = "https://remoteok.com/api"

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(url, headers=headers)
    data = response.json()

    jobs = []

    for job in data[1:25]:

        title = job.get("position", "")
        company = job.get("company", "")
        link = job.get("url", "")

        job_obj = {
            "title": title,
            "company": company,
            "platform": "RemoteOK",
            "link": link
        }

        jobs.append(job_obj)

    if keyword:
        jobs = [
            job for job in jobs
            if keyword.lower() in job["title"].lower()
        ]

    return jobs


# -----------------------
# APPLY JOB
# -----------------------
@app.post("/apply")
def apply_job(application: ApplyRequest, db: Session = Depends(get_db)):

    new_application = JobApplication(
        user_id=application.user_id,
        title=application.title,
        company=application.company,
        link=application.link
    )

    db.add(new_application)
    db.commit()

    return {"message": "Job applied successfully"}


# -----------------------
# APPLICATION HISTORY
# -----------------------
@app.get("/applications")
def get_applications(user_id: int, db: Session = Depends(get_db)):

    apps = db.query(JobApplication).filter(
        JobApplication.user_id == user_id
    ).all()

    return apps


# -----------------------
# AI JOB RECOMMENDATION
# -----------------------
@app.post("/ai-recommend")
def ai_recommend(request: AIRequest):

    url = "https://remoteok.com/api"

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(url, headers=headers)
    data = response.json()

    jobs = []

    for job in data[1:20]:

        jobs.append({
            "title": job.get("position", ""),
            "company": job.get("company", ""),
            "link": job.get("url", "")
        })

    recommendations = recommend_jobs(request.resume_text, jobs)

    return {
        "recommended_jobs": recommendations
    }