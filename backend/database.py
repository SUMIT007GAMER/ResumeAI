
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from pathlib import Path


# Database file location
BASE_DIR = Path(__file__).resolve().parent

DATABASE_URL = f"sqlite:///{(BASE_DIR / 'resumeai.db').as_posix()}"


# Create database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


# Create database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Base class for database models
Base = declarative_base()


# Safely add new columns to an existing database
def migrate_database():

    with engine.begin() as connection:

        result = connection.execute(
            text("PRAGMA table_info(analysis_history)")
        )

        existing_columns = {
            row[1] for row in result.fetchall()
        }

        new_columns = {
            "ats_breakdown": "TEXT",
            "suggestions": "TEXT",
            "semantic_rating": "VARCHAR(100)",
            "matched_skills": "TEXT",
            "missing_skills": "TEXT",
            "job_suggestions": "TEXT"
        }

        for column_name, column_type in new_columns.items():

            if column_name not in existing_columns:

                connection.execute(
                    text(
                        f"ALTER TABLE analysis_history "
                        f"ADD COLUMN {column_name} {column_type}"
                    )
                )


# Database connection dependency
def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
