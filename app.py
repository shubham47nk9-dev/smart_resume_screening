from flask import Flask, render_template, request, send_file
from utils import extract_text_from_pdf, calculate_similarity
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet
import matplotlib
matplotlib.use('Agg')  # Required for Render deployment
import matplotlib.pyplot as plt
import io
from utils import extract_text_from_pdf, calculate_similarity, extract_skills, recommend_jobs, generate_learning_plan



import os

app = Flask(__name__)

global_results = []


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    global global_results

    job_desc = request.form['job_description'].lower()
    resume_files = request.files.getlist('resumes')

    results = []

    jd_skills = extract_skills(job_desc)

    for file in resume_files:
        if file:
            resume_text = extract_text_from_pdf(file)
            score = calculate_similarity(job_desc, resume_text)

            resume_skills = extract_skills(resume_text)
            job_recommendations = recommend_jobs(resume_skills)


            matched_skills = list(set(jd_skills) & set(resume_skills))
            missing_skills = list(set(jd_skills) - set(resume_skills))
            learning_plan = generate_learning_plan(jd_skills, resume_skills)


            skill_match_percent = 0
            if jd_skills:
                skill_match_percent = round(
                    (len(matched_skills) / len(jd_skills)) * 100, 2
                )

            if score >= 60:
              decision = "Strong Match"
              feedback = "Excellent alignment with the job requirements."
            else:
              decision = "Needs Skill Enhancement"
              feedback = "You're close! Improve the recommended skills below to increase your match score."

            results.append({
              "name": file.filename,
              "score": score,
              "decision": decision,
              "feedback": feedback,
              "matched_skills": matched_skills,
              "missing_skills": missing_skills,
              "skill_match_percent": skill_match_percent,
              "job_recommendations": job_recommendations,
              "learning_plan": learning_plan
              
    
})


    results = sorted(results, key=lambda x: x['score'], reverse=True)
    global_results = results

    total = len(results)
    shortlisted = len([r for r in results if r["decision"] == "Shortlisted"])
    rejected = total - shortlisted
    top_score = results[0]["score"] if results else 0

    # 📊 Score Distribution Chart
    scores = [r["score"] for r in results]

    if scores:
        plt.figure()
        plt.bar(range(len(scores)), scores)
        plt.title("Candidate Score Distribution")
        plt.xlabel("Candidates")
        plt.ylabel("Score (%)")
        plt.tight_layout()
        plt.savefig("static/score_chart.png")
        plt.close()

        # 📊 Skill Match Distribution
        skill_percents = [r["skill_match_percent"] for r in results]

        plt.figure()
        plt.bar(range(len(skill_percents)), skill_percents)
        plt.title("Skill Match Percentage")
        plt.xlabel("Candidates")
        plt.ylabel("Skill Match (%)")
        plt.tight_layout()
        plt.savefig("static/skill_chart.png")
        plt.close()

        # 📊 Decision Breakdown
        plt.figure()
        plt.pie(
            [shortlisted, rejected],
            labels=["Shortlisted", "Rejected"],
            autopct='%1.1f%%'
        )
        plt.title("Hiring Decision Breakdown")
        plt.tight_layout()
        plt.savefig("static/decision_chart.png")
        plt.close()

    return render_template(
        'result.html',
        results=results,
        total=total,
        shortlisted=shortlisted,
        top_score=top_score
    )


    # Sort by highest score
    results = sorted(results, key=lambda x: x['score'], reverse=True)
    global_results = results

    total = len(results)
    shortlisted = len([r for r in results if r["decision"] == "Shortlisted"])
    rejected = total - shortlisted
    top_score = results[0]["score"] if results else 0

    # ==============================
    # 📊 Chart 1: Score Distribution
    # ==============================
    scores = [r["score"] for r in results]

    if scores:
        plt.figure()
        plt.bar(range(len(scores)), scores)
        plt.title("Candidate Score Distribution")
        plt.xlabel("Candidates")
        plt.ylabel("Score (%)")
        plt.tight_layout()
        plt.savefig("static/score_chart.png")
        plt.close()

        # ==============================
        # 📊 Chart 2: Decision Breakdown
        # ==============================
        plt.figure()
        plt.pie(
            [shortlisted, rejected],
            labels=["Shortlisted", "Rejected"],
            autopct='%1.1f%%'
        )
        plt.title("Hiring Decision Breakdown")
        plt.tight_layout()
        plt.savefig("static/decision_chart.png")
        plt.close()

    return render_template(
        'result.html',
        results=results,
        total=total,
        shortlisted=shortlisted,
        top_score=top_score
    )


@app.route('/download/<int:index>')
def download(index):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer)

    elements = []
    styles = getSampleStyleSheet()

    resume = global_results[index]

    elements.append(Paragraph("<b>SmartHire - Resume Analysis Report</b>", styles['Title']))
    elements.append(Spacer(1, 0.3 * inch))

    data = [
        ["Resume Name", resume['name']],
        ["Matching Score", f"{resume['score']}%"],
        ["Status", resume['decision']],
        ["Rank", str(index + 1)]
    ]

    table = Table(data, colWidths=[2 * inch, 3 * inch])
    table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
    ]))

    elements.append(table)
    doc.build(elements)

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="Resume_Report.pdf",
        mimetype='application/pdf'
    )


if __name__ == "__main__":
    app.run(debug=True)
