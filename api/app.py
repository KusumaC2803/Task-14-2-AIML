from fastapi import FastAPI
from pydantic import BaseModel

from src.parser import parse_resume, parse_job_description
from src.matcher import calculate_match


app = FastAPI(
    title="PlaceMux Skill Matching API",
    description="Resume and job description parsing with skill matching.",
    version="1.0"
)


class MatchRequest(BaseModel):
    resume: str
    job_description: str


@app.get("/")
def home():
    return {
        "message": "PlaceMux Skill Matching API is running"
    }


@app.post("/parse/resume")
def parse_resume_api(resume: str):
    return parse_resume(resume)


@app.post("/parse/job")
def parse_job_api(job_description: str):
    return parse_job_description(job_description)


@app.post("/match")
def match_resume(request: MatchRequest):

    resume_result = parse_resume(request.resume)

    job_result = parse_job_description(
        request.job_description
    )

    candidate_skills = [
        item["skill"]
        for item in resume_result["skills"]
    ]

    required_skills = [
        item["skill"]
        for item in job_result["required_skills"]
    ]

    match_result = calculate_match(
        required_skills,
        candidate_skills
    )

    return {
        "candidate_skills": candidate_skills,
        "required_skills": required_skills,
        "match_result": match_result
    }