"""Fills the evaluation sheet: expected vs actual top role + score-consistency test.
Run from project root:  python tests/run_tests.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pandas as pd
from resume_parser import parse_resume
from text_cleaner import clean_text
from skill_extractor import SkillExtractor
from job_matcher import load_job_roles, rank_roles

ROOT = Path(__file__).resolve().parent.parent
ext, roles = SkillExtractor(), load_job_roles()
cases = pd.read_csv(ROOT / "tests" / "test_cases.csv")

rows = []
for _, c in cases.iterrows():
    clean = clean_text(parse_resume(str(ROOT / c["test_resume"])))
    skills = ext.extract(clean)
    ranked = rank_roles(clean, skills, roles)
    actual = ranked.loc[0, "role"]
    rows.append({"test_resume": Path(c["test_resume"]).name, "expected_top_role": c["expected_top_role"],
                 "actual_top_role": actual, "top_score": ranked.loc[0, "match_score"],
                 "skills_found": len(skills),
                 "result": "PASS" if actual == c["expected_top_role"] else "CHECK"})
out = pd.DataFrame(rows)
print(out.to_string(index=False))
out.to_csv(ROOT / "tests" / "evaluation_sheet.csv", index=False)

# score consistency: adding a required skill must not lower the score
base = "i know python and sql"
s1 = rank_roles(clean_text(base), ext.extract(clean_text(base)), roles)
more = base + " and excel and pandas and power bi"
s2 = rank_roles(clean_text(more), ext.extract(clean_text(more)), roles)
a = s1[s1.role == "Data Analyst"].match_score.iloc[0]
b = s2[s2.role == "Data Analyst"].match_score.iloc[0]
print(f"\nScore consistency (Data Analyst): {a} -> {b}  {'PASS' if b > a else 'FAIL'}")

# technical-symbol test
t = clean_text("Experienced in C++, C#, and Python. Built APIs with Node.js.")
print("Symbol test:", ext.extract(t))
