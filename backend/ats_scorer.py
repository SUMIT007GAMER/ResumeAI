
import re
from skill_extractor import extract_skills


def normalize_text(text):
    """Normalize extracted resume text."""

    text = re.sub(
        r'(?<![A-Za-z])(?:[A-Z]\s+){2,}[A-Z](?![A-Za-z])',
        lambda m: re.sub(r'\s+', '', m.group()),
        text
    )

    return text.lower()


def score_resume(resume_text):

    text = normalize_text(resume_text)
    original_text = resume_text

    breakdown = {}
    suggestions = []

    # -----------------------------------------
    # 1. CONTACT INFORMATION: 15 MARKS
    # -----------------------------------------

    contact_score = 0

    email = re.search(
        r'\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b',
        original_text
    )

    phone = re.search(
        r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)',
        original_text
    )

    if email:
        contact_score += 5
    else:
        suggestions.append(
            "Add a valid professional email address."
        )

    if phone:
        contact_score += 5
    else:
        suggestions.append(
            "Add a valid 10-digit mobile number."
        )

    if "linkedin.com" in text:
        contact_score += 2.5
    else:
        suggestions.append(
            "Add your LinkedIn profile URL."
        )

    if "github.com" in text:
        contact_score += 2.5
    else:
        suggestions.append(
            "Add your GitHub profile URL."
        )

    breakdown["Contact Information"] = {
        "score": contact_score,
        "maximum": 15
    }

    # -----------------------------------------
    # 2. EDUCATION: 20 MARKS
    # -----------------------------------------

    education_score = 0

    education_heading = any(
        heading in text
        for heading in [
            "education",
            "academic background",
            "qualifications"
        ]
    )

    degree_found = any(
        degree in text
        for degree in [
            "b.tech", "btech", "bachelor",
            "b.sc", "bca", "m.tech",
            "mtech", "mca", "master",
            "degree", "b.e."
        ]
    )

    institution_found = any(
        word in text
        for word in [
            "university", "college", "institute"
        ]
    )

    year_found = bool(
        re.search(r'\b(19|20)\d{2}\b', text)
    )

    if education_heading:
        education_score += 5
    else:
        suggestions.append(
            "Add a clearly labelled Education section."
        )

    if degree_found:
        education_score += 5
    else:
        suggestions.append(
            "Mention your degree or qualification."
        )

    if institution_found:
        education_score += 5
    else:
        suggestions.append(
            "Mention your university or institution."
        )

    if year_found:
        education_score += 5
    else:
        suggestions.append(
            "Include your graduation year or education dates."
        )

    breakdown["Education"] = {
        "score": education_score,
        "maximum": 20
    }

    # -----------------------------------------
    # 3. TECHNICAL SKILLS: 20 MARKS
    # -----------------------------------------

    skills_result = extract_skills(original_text)

    total_skills = skills_result.get("total_skills", 0)

    categories = skills_result.get("categories", {})

    category_count = sum(
        1 for skills in categories.values() if skills
    )

    skills_score = 0

    if "skills" in text or "technologies" in text:
        skills_score += 4
    else:
        suggestions.append(
            "Add a clearly labelled Technical Skills section."
        )

    if total_skills >= 15:
        skills_score += 8
    elif total_skills >= 10:
        skills_score += 6
    elif total_skills >= 5:
        skills_score += 4
    elif total_skills >= 1:
        skills_score += 2
    else:
        suggestions.append(
            "Include relevant technical skills."
        )

    if category_count >= 4:
        skills_score += 8
    elif category_count >= 3:
        skills_score += 6
    elif category_count >= 2:
        skills_score += 4
    elif category_count >= 1:
        skills_score += 2

    if total_skills < 10:
        suggestions.append(
            "Add more relevant technical skills that match your career goals."
        )

    breakdown["Technical Skills"] = {
        "score": skills_score,
        "maximum": 20
    }

    # -----------------------------------------
    # 4. PROJECTS: 20 MARKS
    # -----------------------------------------

    project_score = 0

    project_heading = any(
        heading in text
        for heading in [
            "projects",
            "personal projects",
            "academic projects"
        ]
    )

    if project_heading:
        project_score += 4
    else:
        suggestions.append(
            "Add an Academic or Personal Projects section."
        )

    action_words = [
        "developed", "built", "created",
        "implemented", "designed",
        "integrated", "automated"
    ]

    action_count = sum(
        1 for word in action_words if word in text
    )

    if action_count >= 3:
        project_score += 5
    elif action_count >= 1:
        project_score += 3
    else:
        suggestions.append(
            "Describe what you personally developed or implemented."
        )

    technology_mentions = [
        "python", "java", "react", "fastapi",
        "sql", "mysql", "machine learning",
        "tensorflow", "opencv", "javascript",
        "html", "css", "mongodb", "api"
    ]

    technology_count = sum(
        1 for word in technology_mentions if word in text
    )

    if technology_count >= 5:
        project_score += 5
    elif technology_count >= 3:
        project_score += 4
    elif technology_count >= 1:
        project_score += 2

    measurable_results = re.findall(
        r'\b\d+(?:\.\d+)?\s*(?:%|percent|users|records|datasets|ms|seconds)\b',
        text
    )

    if measurable_results:
        project_score += 3
    else:
        suggestions.append(
            "Include genuine measurable project outcomes where possible."
        )

    if "github.com" in text or "deployed" in text:
        project_score += 3
    else:
        suggestions.append(
            "Add project GitHub links or live demo links where available."
        )

    breakdown["Projects"] = {
        "score": project_score,
        "maximum": 20
    }

    # -----------------------------------------
    # 5. EXPERIENCE: 15 MARKS
    # -----------------------------------------

    experience_score = 0

    # Projects are not professional work experience.
    # Only explicitly documented internships or employment
    # should receive Experience marks.

    experience_heading = any(
        heading in text
        for heading in [
            "work experience",
            "professional experience",
            "internship experience",
            "employment history",
            "employment experience"
        ]
    )

    if experience_heading:

        experience_score += 4

        role_words = [
            "intern", "developer", "engineer",
            "analyst", "trainee", "freelance",
            "employee", "consultant"
        ]

        if any(word in text for word in role_words):
            experience_score += 4

        responsibility_words = [
            "responsibilities", "collaborated",
            "managed", "contributed",
            "maintained", "improved"
        ]

        responsibility_count = sum(
            1 for word in responsibility_words if word in text
        )

        if responsibility_count >= 3:
            experience_score += 4
        elif responsibility_count >= 1:
            experience_score += 2

        if re.search(r'\b(19|20)\d{2}\b', text):
            experience_score += 3

    else:
        suggestions.append(
            "Consider adding internships or professional work experience when available."
        )

    breakdown["Experience"] = {
        "score": experience_score,
        "maximum": 15
    }

    # -----------------------------------------
    # 6. CERTIFICATIONS: 10 MARKS
    # -----------------------------------------

    certification_score = 0

    certification_heading = any(
        heading in text
        for heading in [
            "certifications",
            "certificates",
            "certification"
        ]
    )

    providers = [
        "coursera", "udemy", "nptel",
        "microsoft", "google", "ibm",
        "oracle", "aws", "infosys"
    ]

    provider_found = any(
        provider in text for provider in providers
    )

    if certification_heading:
        certification_score += 4

        if provider_found:
            certification_score += 3

        if re.search(r'\b(19|20)\d{2}\b', text):
            certification_score += 3

    else:
        suggestions.append(
            "Add relevant certifications if you have completed any."
        )

    breakdown["Certifications"] = {
        "score": certification_score,
        "maximum": 10
    }

    # -----------------------------------------
    # 7. RESUME READABILITY
    # -----------------------------------------

    word_count = len(original_text.split())

    if word_count < 150:
        suggestions.append(
            "Your resume is relatively short. Add relevant details about projects, skills and education."
        )

    elif word_count > 1000:
        suggestions.append(
            "Consider removing unnecessary information to improve readability."
        )

    # Remove duplicate suggestions
    suggestions = list(dict.fromkeys(suggestions))

    # -----------------------------------------
    # 8. FINAL SCORE
    # -----------------------------------------

    total_score = sum(
        item["score"] for item in breakdown.values()
    )

    maximum_score = sum(
        item["maximum"] for item in breakdown.values()
    )

    ats_score = round(
        (total_score / maximum_score) * 100
    )

    if ats_score >= 85:
        rating = "Strong"
    elif ats_score >= 70:
        rating = "Good"
    elif ats_score >= 50:
        rating = "Moderate"
    else:
        rating = "Needs Improvement"

    return {
        "ats_readiness_score": ats_score,
        "maximum_score": maximum_score,
        "rating": rating,
        "breakdown": breakdown,
        "suggestions": suggestions,
        "detected_skills": skills_result
    }
