from pathlib import Path
import re

import fitz
import ollama

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import uuid

# 1. CREATE FASTAPI APPLICATION

app = FastAPI(title="AI Document Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. SERVE FRONTEND FILES

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

# 3. PDF QUESTION MODEL

class PDFQuestion(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=1000
    )

# 4. PDF STORAGE

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

pdf_storage = {
    "text": "",
    "filename": ""
}

# 5. FRONTEND ROUTES

@app.get("/")
def home():
    return FileResponse("static/home.html")

@app.get("/pdf-assistant")
def pdf_assistant():
    return FileResponse("static/index.html")


@app.get("/ats-analyzer")
def ats_analyzer():
    return FileResponse("static/ats-analyzer/index.html")

# 6. PDF UPLOAD

@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    pdf_bytes = await file.read()

    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid PDF."
        )

    try:

        with fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        ) as document:

            text = "\n".join(
                page.get_text() for page in document
            )

            page_count = len(document)

        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="No selectable text found. Scanned PDFs need OCR."
            )

        pdf_storage["text"] = text
        pdf_storage["filename"] = Path(file.filename).name

        return {
            "message": "PDF uploaded successfully!",
            "filename": pdf_storage["filename"],
            "pages": page_count,
            "characters_extracted": len(text),
            "text_preview": text[:1000]
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Could not read this PDF."
        ) from exc

# 7. ASK QUESTIONS ABOUT PDF

@app.post("/ask-pdf")
def ask_pdf(data: PDFQuestion):

    if not pdf_storage["text"].strip():
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF first."
        )

    prompt = f"""
    You are an AI PDF Assistant.

    Answer the user's question using only the
    information provided in the PDF text.

    If the answer is not available in the PDF,
    clearly say that the information is not
    found in the document.

    PDF CONTENT:
    {pdf_storage["text"]}

    USER QUESTION:
    {data.question}
    """

    try:

        response = ollama.chat(
            model="llama3.2",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return {
            "filename": pdf_storage["filename"],
            "question": data.question,
            "answer": response["message"]["content"]
        }

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Could not connect to the AI model. Check Ollama and Llama 3.2."
        ) from exc

# 8. ATS SKILL VOCABULARY

skill_vocabulary = {
    "python", "java", "javascript", "typescript",
    "c++", "c#", "sql", "mysql", "postgresql",
    "mongodb", "html", "css", "fastapi",
    "django", "flask", "spring boot",
    "rest api", "api", "git", "github",
    "machine learning", "deep learning",
    "artificial intelligence", "data analysis",
    "pandas", "numpy", "scikit-learn",
    "tensorflow", "pytorch", "excel",
    "power bi", "tableau", "aws", "azure",
    "docker", "kubernetes", "linux",
    "communication", "problem solving",
    "teamwork", "leadership",
    "database management", "backend development",
    "frontend development"
}

# 9. SKILL MATCHING FUNCTION

def contains_skill(skill, source_text):

    pattern = (
        r'(?<![a-z0-9])'
        + re.escape(skill)
        + r'(?![a-z0-9])'
    )

    return bool(
        re.search(pattern, source_text)
    )

# 10. ATS RESUME ANALYZER

@app.post("/analyze-resume")
async def analyze_resume(
    file: UploadFile = File(...),
    job_description: str = Form(...)
):

    # 1. Validate PDF

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF resume."
        )

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Please provide a job description."
        )

    # 2. Read PDF

    pdf_bytes = await file.read()

    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    try:

        with fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        ) as document:

            resume_text = "\n".join(
                page.get_text() for page in document
            )

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Could not read the resume PDF."
        ) from exc

    if not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No selectable text found in this resume."
        )

    # 3. Convert text to lowercase

    text = resume_text.lower()
    jd = job_description.lower()

    # 4. Check email

    email_found = bool(
        re.search(
            r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',
            text
        )
    )

    # 5. Check phone number

    phone_numbers = re.findall(
        r'(?<!\d)(?:\+?\d[\d\s().-]{8,}\d)(?!\d)',
        resume_text
    )

    phone_found = any(
        10 <= len(re.sub(r'\D', '', number)) <= 15
        for number in phone_numbers
    )

    # 6. Check resume sections

    sections = {
        "Education": r'\beducation\b|\bacademic\b',
        "Skills": r'\bskills\b|\btechnical skills\b',
        "Experience": r'\bexperience\b|\bemployment\b|\bwork history\b',
        "Projects": r'\bprojects\b|\bproject experience\b'
    }

    section_results = {}

    for section, pattern in sections.items():

        section_results[section] = bool(
            re.search(pattern, text)
        )

    # 7. Extract job description skills

    keywords = {
        skill for skill in skill_vocabulary
        if contains_skill(skill, jd)
    }

    # 8. Extract resume skills

    resume_skills = {
        skill for skill in skill_vocabulary
        if contains_skill(skill, text)
    }

    # 9. Compare skills

    matched_keywords = sorted(
        keywords & resume_skills
    )

    missing_keywords = sorted(
        keywords - resume_skills
    )

    # 10. Calculate ATS score

    score = 0

    if email_found:
        score += 10

    if phone_found:
        score += 10

    score += sum(
        section_results.values()
    ) * 10

    if keywords:

        keyword_score = round(
            (len(matched_keywords) / len(keywords)) * 40
        )

        score += keyword_score

    # 11. Generate suggestions

    suggestions = []

    if not email_found:
        suggestions.append(
            "Add a valid email  address."
        )

    if not phone_found:
        suggestions.append(
            "Add a valid contact number."
        )

    for section, found in section_results.items():

        if not found:
            suggestions.append(
                f"Add a {section} section to your resume."
            )

    if missing_keywords:
        suggestions.append(
            "Review the missing job keywords and add relevant ones "
            "where they accurately describe your experience."
        )

    if not suggestions:
        suggestions.append(
            "Your resume passed all basic checks. Review its content "
            "and relevance to the job description."
        )

    # 12. Return analysis report

    return {
        "filename": file.filename,
        "estimated_ats_score": score,
        "email_found": email_found,
        "phone_found": phone_found,
        "sections": section_results,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords,
        "suggestions": suggestions,
        "message": "Resume analysis completed successfully."
    }