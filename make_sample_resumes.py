"""Generates 3 anonymous sample resumes (DOCX) into sample_resumes/."""
from docx import Document

RESUMES = {
 "resume_A_data_analyst.docx": ("Education", "B.Sc Statistics, Sample University",
   "Skills", "Python, SQL, MySQL, Advanced Excel, Pandas, Power BI, Tableau, statistics, data cleaning, Matplotlib",
   "Projects", "Sales dashboard in Power BI; EDA on retail data using Pandas and SQL; hypothesis testing on survey data.",
   "Experience", "Data analyst intern: built weekly reports with Excel and SQL, cleaned datasets, presented insights."),
 "resume_B_ml_engineer.docx": ("Education", "B.Tech Computer Science, Sample Institute",
   "Skills", "Python, machine learning, scikit-learn, Pandas, NumPy, FastAPI, Docker, MLflow, Git, model deployment, XGBoost",
   "Projects", "Churn prediction with scikit-learn pipelines; deployed model with FastAPI and Docker; tracked runs in MLflow.",
   "Experience", "ML intern: trained and deployed models, wrote REST APIs, used GitHub Actions for CI/CD."),
 "resume_C_nlp_engineer.docx": ("Education", "M.Tech AI, Sample University",
   "Skills", "Python, NLP, transformers, Hugging Face, spaCy, PyTorch, NLTK, text classification, deep learning, BERT",
   "Projects", "Fine-tuned BERT for sentiment analysis; named entity recognition with spaCy; Hugging Face pipelines.",
   "Experience", "NLP research intern: built text classification models using transformers and PyTorch."),
}
for fname, parts in RESUMES.items():
    d = Document()
    d.add_heading("Sample Candidate", 0)
    d.add_paragraph("email: sample@example.com | phone: +91 98765 43210")
    for i in range(0, len(parts), 2):
        d.add_heading(parts[i], 1)
        d.add_paragraph(parts[i + 1])
    d.save(f"sample_resumes/{fname}")
print("created", len(RESUMES), "sample resumes")
