"""Build a downloadable Markdown analysis report."""
from datetime import date

DISCLAIMER = ("Match scores are automated estimates for learning guidance. They are NOT "
              "recruiter decisions, and a missing keyword does not always mean missing ability.")


def build_report(target_role, score, found, missing, ranked_df, roadmap, grouped_skills) -> str:
    L = [f"# Resume Analysis Report", f"_Generated: {date.today().isoformat()}_", "",
         f"**Target Role:** {target_role}", f"**Resume Match Score:** {score}%", "",
         "## Skills Found in Resume"]
    for cat, skills in grouped_skills.items():
        L.append(f"- **{cat}:** {', '.join(skills)}")
    L += ["", "## Skills Found for Target Role"] + ([f"- {s}" for s in found] or ["- None yet"])
    L += ["", "## Missing Skills"] + ([f"- {s}" for s in missing] or ["- None - great coverage!"])
    L += ["", "## Recommended Roles (Top 3)"]
    for i, r in ranked_df.head(3).iterrows():
        L.append(f"{i + 1}. {r['role']} - {r['match_score']}%")
    L += ["", "## Suggested Roadmap"]
    if not roadmap:
        L.append("No gaps found for this role.")
    for w in roadmap:
        L.append(f"- **Week {w['week']}:** {', '.join(w['skills'])}")
        for t, p in zip(w["topics"], w["practice"]):
            L.append(f"  - Learn: {t}  |  Practice: {p}")
    L += ["", "---", f"_{DISCLAIMER}_"]
    return "\n".join(L)
