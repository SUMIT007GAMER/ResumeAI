
import re
from skill_extractor import SKILL_DATABASE, extract_skills


def extract_job_skills(job_description):

    text = job_description.lower()
    found_skills = []

    for category, skills in SKILL_DATABASE.items():

        for skill in skills:

            pattern = (
                r"(?<![a-z0-9])"
                + re.escape(skill.lower())
                + r"(?![a-z0-9])"
            )

            if re.search(pattern, text):
                found_skills.append(skill)

    return found_skills


def match_job_description(resume_text, job_description):

    if not job_description.strip():
        return {
            "error": "Job description cannot be empty."
        }

    # Extract resume skills
    resume_result = extract_skills(resume_text)

    resume_skills = []

    for category, skills in resume_result["categories"].items():
        resume_skills.extend(skills)

    # Extract job requirements
    required_skills = extract_job_skills(job_description)

    # Compare skills without case sensitivity
    resume_skill_lookup = {
        skill.lower(): skill for skill in resume_skills
    }

    matched_skills = [
        skill for skill in required_skills
        if skill.lower() in resume_skill_lookup
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill.lower() not in resume_skill_lookup
    ]

    # Calculate job compatibility
    if required_skills:
        match_percentage = round(
            len(matched_skills) / len(required_skills) * 100,
            2
        )
    else:
        match_percentage = 0

    # Generate suggestions
    suggestions = []

    if missing_skills:
        suggestions.append(
            "Consider learning or highlighting these skills: "
            + ", ".join(missing_skills)
        )

    if not required_skills:
        suggestions.append(
            "No recognized technical skills were found in the job description."
        )

    return {
        "match_percentage": match_percentage,
        "total_required_skills": len(required_skills),
        "total_matched_skills": len(matched_skills),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "resume_skills": resume_skills,
        "required_skills": required_skills,
        "suggestions": suggestions
    }
