from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from parser import extract_text, match

app = FastAPI(title="Resume Parser and Job Matcher API")


@app.post("/match")
def match_resume(resume: UploadFile = File(...), job_description: str = Form(...)):
    try:
        text = extract_text(resume.file)
    except Exception:
        raise HTTPException(400, "Could not read this PDF.")
    result = match(text, job_description)
    if not result["required"]:
        raise HTTPException(400, "No known skills found in the job description.")
    return result
