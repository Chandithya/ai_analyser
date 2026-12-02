"""Rule-based learning roadmap: ~2 missing skills per week."""
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).parent / "data"
SKILLS_PER_WEEK = 2


def load_learning_topics(path=None) -> dict:
    df = pd.read_csv(path or DATA_DIR / "learning_topics.csv").fillna("")
    return {r["skill"]: (r["topic"], r["project_idea"]) for _, r in df.iterrows()}


def generate_roadmap(missing_skills: list, topics: dict = None, per_week: int = SKILLS_PER_WEEK) -> list:
    """Return [{'week': 1, 'skills': [...], 'topics': [...], 'practice': '...'}, ...].

    Missing skills keep the order given in the role (core skills first).
    """
    topics = topics if topics is not None else load_learning_topics()
    roadmap = []
    for i in range(0, len(missing_skills), per_week):
        chunk = missing_skills[i:i + per_week]
        tps, practice = [], []
        for s in chunk:
            topic, project = topics.get(s, (f"Learn {s} fundamentals", f"Build a small project using {s}"))
            tps.append(topic)
            practice.append(project)
        roadmap.append({"week": i // per_week + 1, "skills": chunk,
                        "topics": tps, "practice": practice})
    return roadmap
