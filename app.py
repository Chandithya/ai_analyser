"""Module 7: Streamlit dashboard.   Run with:  streamlit run app.py"""
import pandas as pd
import plotly.express as px
import streamlit as st

from resume_parser import parse_resume, ResumeParseError
from text_cleaner import clean_text
from skill_extractor import SkillExtractor, detect_sections
from job_matcher import load_job_roles, rank_roles, skill_gap, custom_role_from_text
from roadmap_generator import generate_roadmap, load_learning_topics
from report_generator import build_report, DISCLAIMER

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")


@st.cache_resource
def get_resources():
    return SkillExtractor(), load_job_roles(), load_learning_topics()


extractor, roles_df, topics = get_resources()

st.title("📄 AI Resume Analyzer & Job Recommendation System")
st.caption("Guidance tool for students - not an automatic hiring or rejection system.")

# ---------------- Sidebar: upload + role selection ----------------
with st.sidebar:
    st.header("1. Upload resume")
    uploaded = st.file_uploader("PDF or DOCX (max 5 MB)", type=["pdf", "docx"])
    if uploaded:
        st.success(f"Uploaded: {uploaded.name}")
    st.header("2. Choose target role")
    target_role = st.selectbox("Target role", roles_df["role"].tolist())
    st.header("3. (Optional) Job description")
    jd_text = st.text_area("Paste a job description to use as a custom role", height=150)
    st.info("Your resume is processed in memory only and is never stored.")

if not uploaded:
    st.info("👈 Upload a resume in the sidebar to get started.")
    st.stop()

# ---------------- Pipeline ----------------
try:
    raw_text = parse_resume(uploaded, uploaded.name)
except ResumeParseError as e:
    st.error(str(e))
    st.stop()

clean = clean_text(raw_text)
skills = extractor.extract(clean)
grouped = extractor.group_by_category(skills)
sections = detect_sections(raw_text)

# add the custom JD as one more role, if provided
all_roles = roles_df
if jd_text.strip():
    custom = custom_role_from_text(clean_text(jd_text), extractor)
    if custom["skills_list"]:
        all_roles = pd.concat([roles_df, pd.DataFrame([custom])], ignore_index=True)
        target_role = st.sidebar.selectbox("Target (incl. custom JD)", all_roles["role"].tolist(),
                                           index=len(all_roles) - 1)
    else:
        st.sidebar.warning("No known skills found in that job description.")

ranked = rank_roles(clean, skills, all_roles)
target_row = all_roles[all_roles["role"] == target_role].iloc[0]
target_score = float(ranked.loc[ranked["role"] == target_role, "match_score"].iloc[0])
gap = skill_gap(skills, target_row)
roadmap = generate_roadmap(gap["missing"], topics)

# ---------------- Dashboard ----------------
c1, c2, c3 = st.columns(3)
c1.metric("Target role", target_role)
c2.metric("Resume match score", f"{target_score:.0f}%")
c3.metric("Skills detected", len(skills))
if len(skills) < 5:
    st.warning("Few skills were detected. Make sure your resume lists skills as text.")

tab1, tab2, tab3, tab4 = st.tabs(["🧠 Extracted skills", "📊 Match scores & roles",
                                  "🧩 Skill gap", "🗺️ Roadmap & report"])

with tab1:
    st.subheader("Skills found in your resume")
    for cat, items in grouped.items():
        st.markdown(f"**{cat}:** " + ", ".join(f"`{s}`" for s in items))
    st.subheader("Sections detected")
    st.write({k.title(): ("✅" if v else "❌ not found") for k, v in sections.items()})
    with st.expander("Show cleaned text (personal contact info removed)"):
        st.text(clean[:3000])

with tab2:
    st.subheader("Match score for every role")
    fig = px.bar(ranked.sort_values("match_score"), x="match_score", y="role", orientation="h",
                 text="match_score", range_x=[0, 100], labels={"match_score": "Match score (%)", "role": ""})
    st.plotly_chart(fig, use_container_width=True)
    st.subheader("🏆 Top 3 recommended roles")
    for i, r in ranked.head(3).iterrows():
        st.markdown(f"**{i + 1}. {r['role']} - {r['match_score']}%**  "
                    f"(skill coverage {r['skill_coverage']}%)")
    with st.expander("How is the score calculated?"):
        st.write("Score = 70% skill coverage (required skills found) + 30% TF-IDF cosine similarity "
                 "between your resume text and the role description.")

with tab3:
    st.subheader(f"Skill gap for {target_role}")
    a, b = st.columns(2)
    a.markdown("### ✅ Skills you have")
    a.write(", ".join(gap["found"]) or "None yet")
    b.markdown("### ❌ Missing skills")
    b.write(", ".join(gap["missing"]) or "None - great coverage!")
    if gap["extra_skills"]:
        st.markdown("**Other skills you have:** " + ", ".join(gap["extra_skills"]))

with tab4:
    st.subheader("Suggested learning roadmap")
    if not roadmap:
        st.success("No gaps found for this role. Focus on projects and interview practice.")
    for w in roadmap:
        st.markdown(f"**Week {w['week']}: {', '.join(w['skills'])}**")
        for t, p in zip(w["topics"], w["practice"]):
            st.markdown(f"- 📘 Learn: {t}  \n- 🛠️ Practice: {p}")
    report = build_report(target_role, target_score, gap["found"], gap["missing"], ranked, roadmap, grouped)
    st.download_button("⬇️ Download analysis report", report, file_name="resume_analysis_report.md",
                       mime="text/markdown")

st.divider()
st.caption(f"⚠️ {DISCLAIMER}")
