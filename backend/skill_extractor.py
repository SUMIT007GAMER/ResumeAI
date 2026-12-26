
import re

SKILL_DATABASE = {
    "Programming Languages": [
        "Python", "Java", "C", "C++", "JavaScript",
        "R", "PHP", "C#", "Go", "Ruby"
    ],

    "Web Development": [
        "HTML", "CSS", "React", "Angular",
        "Node.js", "FastAPI", "Flask", "Django",
        "REST API", "Full Stack Development"
    ],

    "Databases": [
        "SQL", "MySQL", "PostgreSQL", "MongoDB",
        "SQLite", "Database Design"
    ],

    "AI & Machine Learning": [
        "Machine Learning", "Deep Learning", "NLP",
        "Natural Language Processing",
        "Computer Vision", "OpenCV",
        "Scikit-learn", "NumPy", "Pandas",
        "TensorFlow", "PyTorch", "Generative AI"
    ],

    "Tools & Technologies": [
        "Git", "GitHub", "Docker", "Linux",
        "VS Code", "JDBC", "AWS", "Excel",
        "Power BI"
    ],

    "Computer Science Fundamentals": [
        "Data Structures and Algorithms",
        "DSA", "OOP", "Operating Systems",
        "SDLC", "Agile Methodology"
    ]
}


def extract_skills(resume_text):

    found_skills = {}

    text = resume_text.lower()

    for category, skills in SKILL_DATABASE.items():

        matched = []

        for skill in skills:

            pattern = (
                r"(?<![a-z0-9])"
                + re.escape(skill.lower())
                + r"(?![a-z0-9])"
            )

            if re.search(pattern, text):
                matched.append(skill)

        if matched:
            found_skills[category] = matched

    total_skills = sum(
        len(skills)
        for skills in found_skills.values()
    )

    return {
        "categories": found_skills,
        "total_skills": total_skills
    }
