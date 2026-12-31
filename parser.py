"""Core NLP pipeline, shared by app.py, api.py and the notebook."""
import re
from datetime import date
from functools import lru_cache
import pdfplumber
import spacy
from skills import SKILLS

nlp = spacy.load("en_core_web_sm")
THRESHOLD = 0.80


def extract_text(pdf):
    """Accepts a file path or an uploaded file object."""
    with pdfplumber.open(pdf) as doc:
        return "\n".join(page.extract_text() or "" for page in doc.pages)


def tokenize(text):
    """Lowercase tokens; keeps c++, c#, .net and asp.net intact."""
    return re.findall(r"\.net\b|[a-z0-9]+(?:\.[a-z0-9]+)*[+#]*", text.lower())


def preprocess(text):
    """Stop-word removal and lemmatization (shown in the notebook)."""
    return [t.lemma_.lower() for t in nlp(text.lower()) if not (t.is_stop or t.is_punct or t.is_space)]


@lru_cache(maxsize=200_000)
def edit_distance(a, b):
    """Minimum Edit Distance (Levenshtein) with dynamic programming."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def similarity(a, b):
    return 1 - edit_distance(a, b) / max(len(a), len(b), 1)


def ngrams(tokens):
    return {" ".join(tokens[i:i + n]) for n in (1, 2, 3) for i in range(len(tokens) - n + 1)}


def forms(skill):
    return {" ".join(tokenize(x)) for x in [skill, *SKILLS.get(skill, [])]}


def find_skills(text):
    """Exact dictionary and alias matches."""
    grams = ngrams(tokenize(text))
    return sorted(s for s in SKILLS if forms(s) & grams)


def match_one(skill, grams, threshold=THRESHOLD):
    """Return (credit, matched_phrase) for one required skill."""
    names = forms(skill)
    exact = names & grams
    if exact:
        return 1.0, sorted(exact)[0]
    best, phrase = 0.0, ""
    for name in names:
        if len(name) <= 3:          # short skills must match exactly
            continue
        for g in grams:
            if g.count(" ") != name.count(" ") or abs(len(g) - len(name)) > (1 - threshold) * max(len(g), len(name)):
                continue
            s = similarity(name, g)
            if s > best:
                best, phrase = s, g
    return (best, phrase) if best >= threshold else (0.0, "")


def entities(text):
    doc = nlp(text[:100_000])
    head = nlp("\n".join(text.strip().splitlines()[:3]))
    name = next((e.text for e in head.ents if e.label_ == "PERSON"), "Not found")
    orgs = list(dict.fromkeys(e.text.strip() for e in doc.ents if e.label_ == "ORG" and "\n" not in e.text and not find_skills(e.text)))
    exp = re.findall(r"\d+\+?\s*years?|(?:\d{2}/)?(?:19|20)\d{2}\s*(?:-|–|to)\s*(?:(?:\d{2}/)?(?:19|20)\d{2}|current|present)", text, re.I)
    return {"name": name, "organizations": orgs[:8], "experience": list(dict.fromkeys(exp))[:8]}


def match(resume_text, job_text, threshold=THRESHOLD, with_entities=True):
    required = find_skills(job_text)
    grams = ngrams(tokenize(resume_text))
    matched, partial, missing, credit = [], [], [], 0.0
    for skill in required:
        c, phrase = match_one(skill, grams, threshold)
        credit += c
        if c == 1:
            matched.append(skill)
        elif c:
            partial.append({"skill": skill, "found_as": phrase, "similarity": round(c, 2)})
        else:
            missing.append(skill)
    result = {"score": round(100 * credit / len(required), 1) if required else 0.0,
              "required": required, "matched": matched, "partial": partial, "missing": missing,
              "resume_skills": find_skills(resume_text)}
    if with_entities:
        result.update(entities(resume_text))
    return result


MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
DATE = r"(?:(\d{1,2})/|(" + "|".join(MONTHS) + r")[a-z]*\.?\s+)?((?:19|20)\d{2})"
RANGE = re.compile(rf"{DATE}\s*(?:-|–|—|to)\s*(?:{DATE}|(current|present|now))", re.I)


def experience_years(text):
    """Estimate: merged job date ranges, or the largest 'N years' claim."""
    today = date.today()
    spans = []
    for m in RANGE.finditer(text):
        if re.search(r"university|college|school|bachelor|master", text[max(0, m.start() - 60):m.start()], re.I):
            continue
        def month(num, word, year):
            mon = int(num) if num else MONTHS.index(word.lower()) + 1 if word else 1
            return int(year) * 12 + mon
        start = month(*m.group(1, 2, 3))
        end = today.year * 12 + today.month if m.group(7) else month(*m.group(4, 5, 6))
        if 0 < end - start <= 600:
            spans.append((start, end))
    total, last = 0, 0
    for start, end in sorted(spans):
        total += max(0, end - max(start, last))
        last = max(last, end)
    claims = [int(x) for x in re.findall(r"(\d{1,2})\+?\s*years", text, re.I) if int(x) <= 45]
    return round(max([total / 12, *claims]), 1)


def eligibility(skill_score, years, required_years, skill_weight=0.7):
    """Weighted score out of 100 from skills and experience."""
    if required_years <= 0:
        return skill_score
    exp_score = min(years / required_years, 1) * 100
    return round(skill_weight * skill_score + (1 - skill_weight) * exp_score, 1)
