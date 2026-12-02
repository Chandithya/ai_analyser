"""Modules 4, 5, 6: job-role dataset, matching/ranking and skill-gap analysis.

Match score (0-100) = 70% skill coverage + 30% TF-IDF/cosine text similarity.
  * skill coverage : fraction of the role's required skills found in the resume
  * text similarity: cosine similarity between TF-IDF vectors of the resume text
                     and the role text (description + required skills)
Both parts only use job-related text - never personal attributes.
"""
from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_DIR = Path(__file__).parent / "data"

SKILL_WEIGHT = 0.70
TEXT_WEIGHT = 0.30
# Raw cosine between a long resume and a short role text is naturally low
# (~0.1-0.4). This constant rescales it so 0.35 counts as a "full" text match.
COSINE_FULL_MATCH = 0.35
TOKEN_PATTERN = r"[a-z0-9]+(?:[+#]+)?"      # keeps c++ and c#


def load_job_roles(path=None) -> pd.DataFrame:
    df = pd.read_csv(path or DATA_DIR / "job_roles.csv").fillna("")
    df["skills_list"] = df["required_skills"].apply(
        lambda s: [x.strip() for x in str(s).split(";") if x.strip()]
    )
    return df


def custom_role_from_text(jd_text_clean: str, extractor, name="Custom Job Description") -> dict:
    """Build a role from a pasted job description (optional advanced feature)."""
    skills = extractor.extract(jd_text_clean)
    return {"role": name, "skills_list": skills,
            "required_skills": ";".join(skills), "description": jd_text_clean}


def _role_text(row) -> str:
    return f"{row['description']} {' '.join(row['skills_list'])}".lower()


def rank_roles(resume_clean: str, resume_skills: list, roles_df: pd.DataFrame) -> pd.DataFrame:
    """Score every role and return a DataFrame sorted high -> low."""
    role_texts = [_role_text(r) for _, r in roles_df.iterrows()]
    vec = TfidfVectorizer(token_pattern=TOKEN_PATTERN, ngram_range=(1, 2), sublinear_tf=True)
    matrix = vec.fit_transform(role_texts + [resume_clean])
    cos = cosine_similarity(matrix[-1], matrix[:-1]).flatten()

    have = set(resume_skills)
    rows = []
    for (_, role), c in zip(roles_df.iterrows(), cos):
        req = role["skills_list"]
        matched = [s for s in req if s in have]
        coverage = len(matched) / len(req) if req else 0.0
        text_score = min(1.0, c / COSINE_FULL_MATCH)
        score = 100 * (SKILL_WEIGHT * coverage + TEXT_WEIGHT * text_score)
        rows.append({
            "role": role["role"],
            "match_score": round(score, 1),
            "skill_coverage": round(100 * coverage, 1),
            "text_similarity": round(float(c), 3),
            "matched_skills": matched,
            "missing_skills": [s for s in req if s not in have],
        })
    return pd.DataFrame(rows).sort_values("match_score", ascending=False).reset_index(drop=True)


def skill_gap(resume_skills: list, role_row) -> dict:
    """Module 6: found vs missing skills for one role."""
    have = set(resume_skills)
    req = list(role_row["skills_list"])
    found = [s for s in req if s in have]
    missing = [s for s in req if s not in have]
    return {
        "required": req,
        "found": found,
        "missing": missing,
        "extra_skills": sorted(have - set(req)),
    }
