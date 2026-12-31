
import html
import io
import zipfile
import pandas as pd
import streamlit as st
from parser import eligibility, entities, experience_years, extract_text, find_skills, match

TITLE = "Intelligent Resume Parser & Job Matcher"
st.set_page_config(page_title=TITLE, page_icon="📄", layout="wide", initial_sidebar_state="expanded")

THEME = "teal"  # "navy", "teal" or "gold"
THEMES = {  # dark, accent, second, page, box
    "navy": ("#0B1F3A", "#1D4ED8", "#60A5FA", "#F7F9FC", "#EAF0F8"),
    "teal": ("#14213D", "#0FA3A3", "#0FA3A3", "#F5F7FB", "#E8ECF6"),
    "gold": ("#18181B", "#92651A", "#D4A84B", "#FAF9F6", "#F1EEE7"),
}
DARK, ACCENT, SECOND, PAGE, BOX = THEMES[THEME]
CSS = """<style>
[data-testid="stSidebar"]{background:DARK}[data-testid="stSidebar"] *{color:#fff}
.hero{background:DARK;color:#fff;padding:1.8rem 2rem;border-radius:14px;border-bottom:6px solid SECOND;margin-bottom:1.2rem}
.hero h1{color:#fff;margin:0;font-size:2.1rem}
.card{background:#fff;color:DARK;border-radius:12px;padding:1.2rem;border-left:8px solid var(--c);box-shadow:0 4px 14px #00000014;margin-bottom:.8rem}
.pct{float:right;font-size:2.2rem;font-weight:800;color:var(--c)}
.bar{height:9px;background:#E5E7EB;border-radius:5px;margin:.7rem 0}.bar div{height:100%;background:var(--c);border-radius:5px}
.tag{display:inline-block;padding:.15rem .6rem;margin:.15rem;border-radius:20px;color:#111}
.g{background:#BBF7D0}.a{background:#FDE68A}.r{background:#FECACA}
.stButton button[kind="primary"]{background:ACCENT;color:#fff;border:0;padding:.8rem;font-size:1.1rem}
[data-testid="stSidebarCollapseButton"]{display:none}
.card h4{color:ACCENT;margin:0 0 .2rem;padding:0}
.about{opacity:.85;font-size:.9rem;text-align:center}
.steps{background:#ffffff14;border:1px solid #ffffff2b;border-radius:12px;padding:.9rem 1rem;line-height:1.9}
[data-testid="stSidebar"] svg *{transform-box:fill-box;transform-origin:center}
.tick{animation:tick 4s ease-out infinite backwards}
.scan{animation:scan 4s ease-in-out infinite}
.flow{animation:flow 1s linear infinite}
.ring{animation:ring 4s ease-in-out infinite}
[data-testid="stSidebar"] svg .grow{transform-origin:left;animation:grow 4s ease-in-out infinite backwards}
@keyframes tick{0%{opacity:0;transform:scale(0)}12%{opacity:1;transform:scale(1.3)}20%,85%{opacity:1;transform:scale(1)}100%{opacity:0}}
@keyframes scan{50%{transform:translateY(137px)}}
@keyframes flow{to{stroke-dashoffset:-13}}
@keyframes ring{0%{stroke-dashoffset:264}55%,85%{stroke-dashoffset:45}100%{stroke-dashoffset:264}}
@keyframes grow{0%{transform:scaleX(0)}55%,85%{transform:scaleX(1)}100%{transform:scaleX(0)}}
@media (prefers-reduced-motion:reduce){[data-testid="stSidebar"] svg *{animation:none !important}}
</style>"""
for key, value in [("DARK", DARK), ("ACCENT", ACCENT), ("SECOND", SECOND)]:
    CSS = CSS.replace(key, value)
st.markdown(CSS, unsafe_allow_html=True)


def hero(title, text):
    st.markdown(f'<div class="hero"><h1>{title}</h1>{text}</div>', unsafe_allow_html=True)


def tags(items, cls):
    return "".join(f'<span class="tag {cls}">{html.escape(i)}</span>' for i in items)


def pdf_files(uploads):
    """Yield (name, bytes) from PDFs and from PDFs inside ZIP files."""
    for f in uploads:
        if f.name.lower().endswith(".zip"):
            try:
                with zipfile.ZipFile(f) as z:
                    for n in z.namelist():
                        if n.lower().endswith(".pdf") and not n.startswith("__MACOSX"):
                            yield n, z.read(n)
            except Exception:
                st.error(f"{f.name}: could not open this ZIP.")
        else:
            yield f.name, f.getvalue()


@st.cache_data(show_spinner=False)
def read_pdf(data):
    return extract_text(io.BytesIO(data))


def sidebar_art():
    def tick(x, y, delay):
        return (f'<g class="tick" style="animation-delay:{delay}s"><circle cx="{x}" cy="{y}" r="8" fill="#22C55E"/>'
                f'<path d="M{x-4} {y}l3 3 5-6" fill="none" stroke="#fff" stroke-width="2"/></g>')

    if THEME == "navy":  # a resume is scanned and skills are ticked one by one
        art = '<rect x="45" y="10" width="110" height="145" rx="8" fill="#fff"/>'
        art += f'<circle cx="70" cy="36" r="12" fill="{ACCENT}"/><path d="M90 31h45M90 43h30" stroke="#94A3B8" stroke-width="5" stroke-linecap="round"/>'
        for i, y in enumerate([70, 92, 114, 136]):
            art += f'<path d="M60 {y}h60" stroke="#CBD5E1" stroke-width="7" stroke-linecap="round"/>' + tick(140, y, i * .6)
        art += f'<rect class="scan" x="38" y="14" width="124" height="4" rx="2" fill="{SECOND}"/>'
    elif THEME == "teal":  # resume skills connect to job requirements
        art = ""
        for x, label in [(10, "CV"), (130, "JOB")]:
            art += (f'<rect x="{x}" y="25" width="60" height="120" rx="8" fill="#fff"/>'
                    f'<text x="{x+30}" y="46" text-anchor="middle" font-size="14" font-weight="700" fill="{ACCENT}">{label}</text>')
            for y in [68, 95, 122]:
                art += f'<rect x="{x+10}" y="{y-5}" width="40" height="10" rx="5" fill="#CBD5E1"/>'
        for i, y in enumerate([68, 95, 122]):
            art += f'<path class="flow" d="M70 {y}H130" stroke="{SECOND}" stroke-width="3" stroke-dasharray="7 6"/>' + tick(100, y, i * .8)
    else:  # a match ring and skill bars fill up
        art = ('<circle cx="100" cy="55" r="42" fill="none" stroke="#ffffff22" stroke-width="10"/>'
               f'<circle class="ring" cx="100" cy="55" r="42" fill="none" stroke="{SECOND}" stroke-width="10" '
               'stroke-linecap="round" stroke-dasharray="264" style="transform:rotate(-90deg)"/>'
               '<circle cx="100" cy="45" r="11" fill="#fff"/><path d="M80 78c3-27 37-27 40 0z" fill="#fff"/>')
        for i, (y, w) in enumerate([(112, 140), (130, 110), (148, 125)]):
            art += (f'<rect x="30" y="{y}" width="140" height="8" rx="4" fill="#ffffff22"/>'
                    f'<rect class="grow" style="animation-delay:{i*.3}s" x="30" y="{y}" width="{w}" height="8" rx="4" fill="{SECOND}"/>')
    return f'<svg viewBox="0 0 200 165" width="100%">{art}</svg>'


st.sidebar.title("📄 Resume Matcher")
st.sidebar.markdown(sidebar_art(), unsafe_allow_html=True)
page = st.sidebar.radio("Menu", ["Home", "Screen Resumes", "About"])
st.sidebar.markdown('<div class="steps"><b>Quick steps</b><br>📤 Upload resumes<br>📝 Paste the job<br>🏆 See the top 5</div>', unsafe_allow_html=True)

def section(title, items):
    st.subheader(title)
    for head, text in items:
        st.markdown(f'<div class="card" style="--c:{ACCENT}"><h4>{head}</h4>{text}</div>', unsafe_allow_html=True)


if page == "Home":
    hero(TITLE, "Smart, consistent and faster candidate screening with Natural Language Processing.")
    st.markdown("""
### Welcome
Hiring the right person starts with reading resumes carefully. When hundreds of applications arrive for one vacancy, this becomes slow and tiring. This system reads every resume, compares it with the job requirements and presents a ranked shortlist with a clear reason behind each score.
""")
    section("How it works", [
        ("📤 1. Upload resumes", "Upload many PDF resumes together, or one ZIP file. The text of every resume is read automatically."),
        ("📝 2. Describe the job", "Paste the job description with its required skills, then set the required experience and minimum eligibility."),
        ("🏆 3. Get the shortlist", "See the top 5 candidates with matched and missing skills, and download the full ranking as CSV."),
    ])
    section("Key features", [
        ("✏️ Typo tolerant matching", "A skill written as “Pythn” can still be recognised as Python."),
        ("📚 Bulk screening", "Check 100 or more resumes in one go."),
        ("🔍 Transparent results", "Every score shows which skills matched, which are close matches and which are missing."),
        ("⚖️ Flexible scoring", "You decide how much skills and experience count towards eligibility."),
    ])
    section("Who can use it?", [
        ("👥 HR teams", "Shortlist applicants for a vacancy using the same rules for everyone."),
        ("🤝 Recruiters", "Compare many candidates against one set of requirements."),
        ("🎓 Job seekers", "Find out which required skills are missing from a resume."),
    ])
    st.markdown("""
### Tips for better results
- Write the required skills clearly in the job description.
- Use text-based PDFs, because scanned images cannot be read.
- Review the shortlisted resumes yourself before making a decision.
""")
    st.info("Select **Screen Resumes** from the sidebar to start.")
    st.stop()

if page == "About":
    hero("About the Project", "An NLP-based resume screening and skill matching system.")
    page1, page2 = st.tabs(["📘 Page 1: Overview", "⚙️ Page 2: How It Works"])
    page1.markdown("""
## Introduction
Intelligent Resume Parser & Job Matcher is a Natural Language Processing project that automates the first stage of candidate screening. It takes resumes in PDF format and a job description, then reports how well each candidate fits the job.

## Problem Statement
Manual screening takes a lot of time and depends on the reviewer’s attention. Simple keyword filters are faster, but they need exact words. A candidate who writes “Machin Lerning” may be rejected even though they have the skill. Resumes also come in many different layouts.

## Objectives
- Extract text from PDF resumes.
- Identify skills, names, organizations and experience.
- Match skills even when they contain spelling mistakes.
- Calculate a percentage score for each candidate.
- Rank candidates and highlight missing skills.

## Scope
The system is built for first-stage screening. It helps HR teams narrow down a large number of applications. It does not replace interviews or human judgement.

## Expected Benefits
Less time spent reading resumes, the same rules applied to every candidate and a clear reason behind every score.
""")
    page2.markdown("""
## Methodology
**1. Text extraction.** pdfplumber reads the text of each PDF page by page.

**2. Text processing.** The text is lowercased and split into words, while names such as C++, C# and .NET are kept intact.

**3. Information extraction.** spaCy Named Entity Recognition finds names and organizations. A skill dictionary finds technical and professional skills.

**4. Fuzzy matching.** Minimum Edit Distance counts the insertions, deletions and substitutions needed to turn one word into another.

**5. Scoring and ranking.** Candidates are sorted by their eligibility score.

## Matching Rules
| Case | Credit |
|---|---|
| Exact match | Full |
| Similarity of 80% or more | Partial, equal to the similarity |
| Similarity below 80% | None |
| Skills of 3 letters or fewer | Exact match only |

## Eligibility Score
The skill score and experience score are combined using the weight you choose. With a 70% skill weight, a skill score of 80 and an experience score of 100 give **86%**.

## Technologies
Python, spaCy, pdfplumber, pandas, Streamlit and FastAPI.

## Limitations
- Scanned PDFs cannot be read.
- Only skills listed in the dictionary are detected.
- Experience is estimated from dates in the resume.
- Name and organization detection can make mistakes.

## Future Work
OCR for scanned resumes, a larger skill dictionary and support for Word documents.
""")
    st.stop()

hero(TITLE, "Upload resumes, describe the job and screen the candidates.")
uploads = st.file_uploader("Upload resumes (PDFs or one ZIP)", type=["pdf", "zip"], accept_multiple_files=True)
jd = st.text_area("Job description", placeholder="Example: Required skills: recruitment, payroll, onboarding", height=150)
need_years = st.number_input("Required experience (years)", 0, 30, value=None, placeholder="Example: 3")
weight = st.number_input("Skills weight % (rest goes to experience)", 0, 100, value=None, placeholder="Example: 70")
minimum = st.number_input("Minimum eligibility %", 0, 100, value=None, placeholder="Example: 60")

if st.button("Screen Candidates", type="primary", width="stretch"):
    st.session_state.pop("results", None)
    files = list(pdf_files(uploads or []))
    if None in (need_years, weight, minimum):
        st.warning("Fill in experience, skills weight and minimum eligibility.")
    elif not files:
        st.warning("Add PDF resumes or a ZIP first.")
    elif not find_skills(jd):
        st.warning("No known skills in the job description. Add them to skills.py.")
    else:
        rows, failed = [], []
        progress = st.progress(0.0)
        for i, (name, data) in enumerate(files, 1):
            try:
                text = read_pdf(data)
                if not text.strip():
                    raise ValueError("no text")
                r = match(text, jd, with_entities=False)
                years = experience_years(text)
                rows.append({**r, "file": name, "text": text, "years": years,
                             "final": eligibility(r["score"], years, need_years, weight / 100)})
            except Exception:
                failed.append(name)
            progress.progress(i / len(files), f"Reading {i} of {len(files)}")
        rows.sort(key=lambda r: (-r["final"], -r["years"]))
        st.session_state.results = (rows, failed)

if "results" in st.session_state and minimum is not None:
    rows, failed = st.session_state.results
    if failed:
        st.warning(f"Could not read {len(failed)} file(s): {', '.join(failed[:5])}")
    if rows:
        x, y, z = st.columns(3)
        x.metric("Resumes screened", len(rows))
        y.metric("Eligible", sum(r["final"] >= minimum for r in rows))
        z.metric("Best score", f"{rows[0]['final']:.0f}%")

        st.subheader("🏆 Top 5 candidates")
        for rank, r in enumerate(rows[:5], 1):
            ok = r["final"] >= minimum
            name = entities(r["text"])["name"]
            title = r["file"] if name == "Not found" else f"{name} ({r['file']})"
            near = [f"{p['skill']} (close match)" for p in r["partial"]]
            st.markdown(
                f'<div class="card" style="--c:{"#059669" if ok else "#EA580C"}"><span class="pct">{r["final"]:.0f}%</span>'
                f'<h3>#{rank} {html.escape(title)}</h3><b>{"✅ Eligible" if ok else "⚠️ Below the cut"}</b> · '
                f'Skills {r["score"]:.0f}% · Experience about {r["years"]} years'
                f'<div class="bar"><div style="width:{r["final"]}%"></div></div>'
                f'{tags(r["matched"], "g")}{tags(near, "a")}{tags(r["missing"], "r")}</div>', unsafe_allow_html=True)

        st.subheader("📋 All candidates")
        table = pd.DataFrame([{"Rank": i, "Resume": r["file"], "Eligibility %": r["final"], "Skills %": r["score"],
                               "Years": r["years"], "Status": "Eligible" if r["final"] >= minimum else "Not eligible",
                               "Missing skills": ", ".join(r["missing"])} for i, r in enumerate(rows, 1)])
        st.dataframe(table, hide_index=True, column_config={
            "Eligibility %": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.0f%%")})
        st.download_button("⬇️ Download results (CSV)", table.to_csv(index=False), "screening.csv")