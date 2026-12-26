
from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from sqlalchemy.sql import func

from database import Base


class AnalysisHistory(Base):

    __tablename__ = "analysis_history"

    id = Column(Integer, primary_key=True, index=True)

    filename = Column(String(255), nullable=False)

    ats_score = Column(Integer, nullable=True)

    ats_rating = Column(String(100), nullable=True)

    ats_breakdown = Column(Text, nullable=True)

    suggestions = Column(Text, nullable=True)

    total_skills = Column(Integer, nullable=True)

    skills_data = Column(Text, nullable=True)

    job_description = Column(Text, nullable=True)

    keyword_match = Column(Float, nullable=True)

    semantic_match = Column(Float, nullable=True)

    semantic_rating = Column(String(100), nullable=True)

    matched_skills = Column(Text, nullable=True)

    missing_skills = Column(Text, nullable=True)

    job_suggestions = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
