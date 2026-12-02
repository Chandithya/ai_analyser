# AI Resume Analyzer & Job Recommendation System

An NLP-based Streamlit app that compares a student's resume (PDF/DOCX) with job roles and returns
a **match score**, **skills found/missing**, **top-3 recommended roles** and a **learning roadmap**.

> Guidance tool only - not for automatic hiring or rejection.

## Workflow
```mermaid
flowchart TD
  A[Upload PDF/DOCX] --> B[Extract text - pypdf / python-docx]
  B --> C[Clean text + remove personal info]
  C --> D[Skill extraction - dictionary + regex]
  D --> E[Load job_roles.csv]
  E --> F[TF-IDF + cosine similarity + skill coverage]
  F --> G[Rank roles / top 3]
  G --> H[Skill gap + roadmap + report]
```

## Setup
```bash
python -m venv venv
venv\Scripts\activate          # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```
Test without the UI: `python make_sample_resumes.py` then `python tests/run_tests.py`.

## Project structure
| File | Purpose |
|---|---|
| `app.py` | Streamlit dashboard |
| `resume_parser.py` | File validation + PDF/DOCX text extraction |
| `text_cleaner.py` | Lowercase, symbol cleanup (keeps C++, C#, .NET), PII removal |
| `skill_extractor.py` | Skill dictionary matching, categories, section detection |
| `job_matcher.py` | TF-IDF, cosine similarity, ranking, skill-gap |
| `roadmap_generator.py` | Rule-based weekly roadmap |
| `report_generator.py` | Downloadable Markdown report |
| `data/` | `job_roles.csv`, `skill_dictionary.csv`, `learning_topics.csv` |
| `tests/` | `test_cases.csv`, `run_tests.py`, generated `evaluation_sheet.csv` |

## How the score works
`score = 70% x skill coverage + 30% x TF-IDF cosine similarity` (rescaled; see `job_matcher.py`).

## Add a new role or skill
Edit the CSVs in `data/` - no code changes needed.

## Responsible AI
- Email, phone and links are removed before analysis; only job-related skills are scored.
- Resumes are processed in memory and never stored.
- Scores are estimates; a missing keyword does not always mean missing ability.

## Limitations
- Keyword matching misses synonyms not in the dictionary (Sentence Transformers could help).
- Scanned/image PDFs have no extractable text (OCR not included).
- Small, manually written role dataset.

## Deployment
Streamlit Community Cloud: push to GitHub, create an app, set main file `app.py`.
Docker: `docker build -t resume-analyzer . && docker run -p 8501:8501 resume-analyzer`.
