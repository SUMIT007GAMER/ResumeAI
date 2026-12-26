
from fastapi import FastAPI, UploadFile, File, HTTPException, Form, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from io import BytesIO
import json

from database import Base, engine, get_db, migrate_database
from models import AnalysisHistory

from resume_parser import extract_resume_text
from skill_extractor import extract_skills
from ats_scorer import score_resume
from job_matcher import match_job_description
from semantic_matcher import semantic_job_match
from report_generator import generate_analysis_report


app = FastAPI(
    title="AI Resume Analyzer",
    description="AI-powered Resume Analyzer and Job Matcher API",
    version="3.2.0"
)


Base.metadata.create_all(bind=engine)
migrate_database()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Resume Analyzer!",
        "status": "Backend is running successfully",
        "version": "3.2.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "AI Resume Analyzer",
        "database": "connected"
    }


async def process_resume(file: UploadFile):

    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided.")

    filename = file.filename.lower()

    if not filename.endswith((".pdf", ".docx")):
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported."
        )

    file_content = await file.read()

    if not file_content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(file_content) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File size must be less than 5 MB."
        )

    try:
        resume_text = extract_resume_text(filename, file_content)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Could not read the uploaded resume."
        )

    if not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text found in resume."
        )

    return resume_text


def get_or_create_history(db: Session, filename: str):

    record = (
        db.query(AnalysisHistory)
        .filter(AnalysisHistory.filename == filename)
        .order_by(AnalysisHistory.id.desc())
        .first()
    )

    if record is None:
        record = AnalysisHistory(filename=filename)
        db.add(record)
        db.commit()
        db.refresh(record)

    return record


def serialize_record(record):

    return {
        "id": record.id,
        "filename": record.filename,
        "ats_score": record.ats_score,
        "ats_rating": record.ats_rating,
        "ats_breakdown": json.loads(record.ats_breakdown) if record.ats_breakdown else {},
        "suggestions": json.loads(record.suggestions) if record.suggestions else [],
        "total_skills": record.total_skills,
        "skills": json.loads(record.skills_data) if record.skills_data else {},
        "job_description": record.job_description,
        "keyword_match": record.keyword_match,
        "semantic_match": record.semantic_match,
        "semantic_rating": record.semantic_rating,
        "matched_skills": json.loads(record.matched_skills) if record.matched_skills else [],
        "missing_skills": json.loads(record.missing_skills) if record.missing_skills else [],
        "job_suggestions": json.loads(record.job_suggestions) if record.job_suggestions else [],
        "created_at": record.created_at.isoformat() if record.created_at else None
    }


@app.post("/upload-resume")
async def upload_resume(file: UploadFile = File(...)):

    try:
        extracted_text = await process_resume(file)

        return {
            "filename": file.filename,
            "message": "Resume uploaded successfully!",
            "extracted_text": extracted_text
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Resume processing failed: {str(error)}"
        )


@app.post("/extract-skills")
async def extract_resume_skills(file: UploadFile = File(...)):

    try:
        resume_text = await process_resume(file)
        result = extract_skills(resume_text)

        return {
            "filename": file.filename,
            "message": "Skills extracted successfully!",
            "total_skills": result["total_skills"],
            "skills": result["categories"]
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Skill extraction failed: {str(error)}"
        )


@app.post("/ats-score")
async def calculate_ats_score(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    try:
        resume_text = await process_resume(file)

        result = score_resume(resume_text)
        skills_result = extract_skills(resume_text)

        record = get_or_create_history(db, file.filename)

        record.ats_score = result["ats_readiness_score"]
        record.ats_rating = result["rating"]
        record.ats_breakdown = json.dumps(result.get("breakdown", {}))
        record.suggestions = json.dumps(result.get("suggestions", []))
        record.total_skills = skills_result["total_skills"]
        record.skills_data = json.dumps(skills_result["categories"])

        db.commit()
        db.refresh(record)

        return {
            "filename": file.filename,
            "message": "ATS readiness analysis completed!",
            **result,
            "analysis_id": record.id
        }

    except HTTPException:
        raise

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"ATS analysis failed: {str(error)}"
        )


@app.post("/match-job")
async def match_resume_with_job(
    file: UploadFile = File(...),
    job_description: str = Form(...),
    db: Session = Depends(get_db)
):

    try:
        resume_text = await process_resume(file)

        result = match_job_description(resume_text, job_description)

        record = get_or_create_history(db, file.filename)

        record.job_description = job_description
        record.keyword_match = result["match_percentage"]
        record.matched_skills = json.dumps(result.get("matched_skills", []))
        record.missing_skills = json.dumps(result.get("missing_skills", []))
        record.job_suggestions = json.dumps(result.get("suggestions", []))

        db.commit()
        db.refresh(record)

        return {
            "filename": file.filename,
            "message": "Job matching completed successfully!",
            "analysis_id": record.id,
            **result
        }

    except HTTPException:
        raise

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Job matching failed: {str(error)}"
        )


@app.post("/semantic-match")
async def semantic_match_resume(
    file: UploadFile = File(...),
    job_description: str = Form(...),
    db: Session = Depends(get_db)
):

    try:
        resume_text = await process_resume(file)

        result = semantic_job_match(resume_text, job_description)

        if "semantic_match_percentage" not in result:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Semantic matching failed.")
            )

        record = get_or_create_history(db, file.filename)

        record.job_description = job_description
        record.semantic_match = result["semantic_match_percentage"]
        record.semantic_rating = result.get("rating")

        db.commit()
        db.refresh(record)

        return {
            "filename": file.filename,
            "analysis_id": record.id,
            **result
        }

    except HTTPException:
        raise

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Semantic matching failed: {str(error)}"
        )


@app.get("/history")
def get_analysis_history(db: Session = Depends(get_db)):

    try:
        records = (
            db.query(AnalysisHistory)
            .order_by(AnalysisHistory.id.desc())
            .all()
        )

        history = [serialize_record(record) for record in records]

        return {
            "total_records": len(history),
            "history": history
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not retrieve history: {str(error)}"
        )


@app.get("/history/{analysis_id}")
def get_single_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):

    record = db.query(AnalysisHistory).filter(
        AnalysisHistory.id == analysis_id
    ).first()

    if not record:
        raise HTTPException(status_code=404, detail="Analysis record not found.")

    return serialize_record(record)


@app.delete("/history/{analysis_id}")
def delete_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):

    record = db.query(AnalysisHistory).filter(
        AnalysisHistory.id == analysis_id
    ).first()

    if not record:
        raise HTTPException(status_code=404, detail="Analysis record not found.")

    db.delete(record)
    db.commit()

    return {
        "message": "Analysis history deleted successfully!",
        "deleted_id": analysis_id
    }


@app.get("/history/{analysis_id}/report")
def download_analysis_report(
    analysis_id: int,
    db: Session = Depends(get_db)
):

    record = db.query(AnalysisHistory).filter(
        AnalysisHistory.id == analysis_id
    ).first()

    if not record:
        raise HTTPException(status_code=404, detail="Analysis record not found.")

    try:
        report_data = serialize_record(record)
        pdf_content = generate_analysis_report(report_data)

        filename = f"ResumeAI_Report_{analysis_id}.pdf"

        return StreamingResponse(
            BytesIO(pdf_content),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"'
            }
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"PDF report generation failed: {str(error)}"
        )
