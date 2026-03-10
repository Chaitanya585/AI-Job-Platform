from sentence_transformers import SentenceTransformer, util

# Load AI model
model = SentenceTransformer("all-MiniLM-L6-v2")

def recommend_jobs(resume_text, jobs):

    job_titles = [job["title"] for job in jobs]

    # Convert resume and job titles to embeddings
    resume_embedding = model.encode(resume_text, convert_to_tensor=True)
    job_embeddings = model.encode(job_titles, convert_to_tensor=True)

    # Compute similarity scores
    scores = util.cos_sim(resume_embedding, job_embeddings)[0]

    ranked_jobs = []

    for i, score in enumerate(scores):
        ranked_jobs.append({
            "title": jobs[i]["title"],
            "company": jobs[i]["company"],
            "link": jobs[i]["link"],
            "score": float(score)
        })

    # Sort by highest match
    ranked_jobs = sorted(ranked_jobs, key=lambda x: x["score"], reverse=True)

    return ranked_jobs[:5]