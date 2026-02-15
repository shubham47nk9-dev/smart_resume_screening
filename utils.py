import PyPDF2
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re


# Predefined skill dictionary
SKILL_LIST = [
    "python", "java", "c++", "sql", "excel",
    "machine learning", "deep learning",
    "flask", "django", "tensorflow",
    "pandas", "numpy", "power bi",
    "data analysis", "html", "css",
    "javascript", "react", "aws"
]

# Job Role Skill Mapping
JOB_DATABASE = {
    "Data Analyst": ["python", "sql", "excel", "power bi", "data analysis"],
    "Machine Learning Engineer": ["python", "machine learning", "deep learning", "tensorflow", "numpy", "pandas"],
    "Backend Developer": ["python", "flask", "django", "sql"],
    "Frontend Developer": ["html", "css", "javascript", "react"],
    "Full Stack Developer": ["html", "css", "javascript", "react", "python", "flask"],
    "Cloud Engineer": ["aws", "python"],
}

# Learning roadmap templates
SKILL_ROADMAP = {
    "python": "Learn Python fundamentals → OOP → Data Structures → Build Projects.",
    "sql": "Learn SQL basics → Joins → Aggregations → Practice queries on real datasets.",
    "machine learning": "Learn Statistics → Scikit-learn → Model Building → Deploy ML projects.",
    "deep learning": "Learn Neural Networks → TensorFlow/PyTorch → Build CNN projects.",
    "flask": "Learn Flask basics → Routing → Forms → Deploy apps.",
    "django": "Learn Django models → Views → Authentication → Build REST APIs.",
    "react": "Learn JS fundamentals → React components → Hooks → Build SPA projects.",
    "aws": "Learn Cloud basics → EC2 → S3 → Deployment pipelines.",
    "power bi": "Learn Data modeling → DAX → Dashboards → Real business reports.",
    "data analysis": "Learn Pandas → Data cleaning → Visualization → EDA projects."
}


def generate_learning_plan(jd_skills, resume_skills):
    missing_skills = list(set(jd_skills) - set(resume_skills))

    learning_plan = []

    for skill in missing_skills:
        roadmap = SKILL_ROADMAP.get(skill, "Learn fundamentals and build practical projects.")
        learning_plan.append({
            "skill": skill,
            "roadmap": roadmap
        })

    return learning_plan


def recommend_jobs(resume_skills):
    recommendations = []

    for job, skills in JOB_DATABASE.items():
        matched = list(set(resume_skills) & set(skills))
        match_percent = round((len(matched) / len(skills)) * 100, 2)

        if match_percent >= 40:  # Threshold for suggestion
            recommendations.append({
                "job": job,
                "match_percent": match_percent
            })

    # Sort highest match first
    recommendations = sorted(recommendations,
                             key=lambda x: x["match_percent"],
                             reverse=True)

    return recommendations[:3]  # Top 3 suggestions


def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text()
    return text.lower()


def calculate_similarity(job_desc, resume_text):
    documents = [job_desc, resume_text]

    tfidf = TfidfVectorizer(stop_words='english')
    tfidf_matrix = tfidf.fit_transform(documents)

    score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
    return round(float(score[0][0]) * 100, 2)


def extract_skills(text):
    text = text.lower()
    found_skills = []

    for skill in SKILL_LIST:
        if skill in text:
            found_skills.append(skill)

    return found_skills
