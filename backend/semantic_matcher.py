
from sentence_transformers import SentenceTransformer, util


# Load the pretrained AI model
model = SentenceTransformer("all-MiniLM-L6-v2")


def semantic_job_match(resume_text, job_description):

    if not resume_text.strip():
        return {
            "error": "Resume text cannot be empty."
        }

    if not job_description.strip():
        return {
            "error": "Job description cannot be empty."
        }

    # Convert resume and job description into embeddings
    resume_embedding = model.encode(
        resume_text,
        convert_to_tensor=True
    )

    job_embedding = model.encode(
        job_description,
        convert_to_tensor=True
    )

    # Calculate semantic similarity
    similarity = util.cos_sim(
        resume_embedding,
        job_embedding
    ).item()

    # Convert similarity into percentage
    match_percentage = round(
        max(0, min(similarity, 1)) * 100,
        2
    )

    # Generate rating
    if match_percentage >= 75:
        rating = "Excellent Match"
    elif match_percentage >= 60:
        rating = "Good Match"
    elif match_percentage >= 40:
        rating = "Moderate Match"
    else:
        rating = "Low Match"

    return {
        "semantic_match_percentage": match_percentage,
        "rating": rating,
        "model_used": "all-MiniLM-L6-v2",
        "message": "Semantic AI matching completed successfully!"
    }
