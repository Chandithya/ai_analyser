"""Module 3: controlled-vocabulary skill extraction + section detection."""
import re
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).parent / "data"


def load_skill_dictionary(path=None) -> pd.DataFrame:
    return pd.read_csv(path or DATA_DIR / "skill_dictionary.csv").fillna("")


def _alias_pattern(alias: str) -> re.Pattern:
    # Boundaries that understand C++, C#, .NET: not preceded/followed by an
    # alphanumeric char (or + # inside a token).
    return re.compile(r"(?<![a-z0-9+#.])" + re.escape(alias.lower()) + r"(?![a-z0-9+#])")


class SkillExtractor:
    def __init__(self, skill_df: pd.DataFrame = None):
        self.df = skill_df if skill_df is not None else load_skill_dictionary()
        self.patterns = {}          # skill -> list of compiled alias patterns
        self.categories = {}        # skill -> category
        for _, row in self.df.iterrows():
            aliases = [a.strip() for a in str(row["aliases"]).split("|") if a.strip()]
            aliases.append(row["skill"])
            self.patterns[row["skill"]] = [_alias_pattern(a) for a in set(aliases)]
            self.categories[row["skill"]] = row["category"]

    def extract(self, cleaned_text: str) -> list:
        """Return a sorted list of skills found in cleaned (lowercase) text."""
        found = []
        for skill, pats in self.patterns.items():
            if any(p.search(cleaned_text) for p in pats):
                found.append(skill)
        return sorted(found)

    def group_by_category(self, skills: list) -> dict:
        grouped = {}
        for s in skills:
            grouped.setdefault(self.categories.get(s, "Other"), []).append(s)
        return dict(sorted(grouped.items()))


# ---- simple section detection (optional advanced feature) -------------------
SECTION_HEADINGS = {
    "education": ["education", "academic", "qualification"],
    "projects": ["projects", "project work", "academic projects"],
    "experience": ["experience", "work experience", "internship", "employment"],
    "skills": ["skills", "technical skills", "key skills"],
}


def detect_sections(raw_text: str) -> dict:
    """Return which standard sections exist (heading on its own short line)."""
    lines = [l.strip().lower().rstrip(":") for l in raw_text.splitlines() if l.strip()]
    result = {}
    for section, names in SECTION_HEADINGS.items():
        result[section] = any(
            l in names or (len(l) < 30 and any(l.startswith(n) for n in names)) for l in lines
        )
    return result
