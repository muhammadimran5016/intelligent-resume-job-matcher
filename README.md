# Intelligent Resume Parser & Job Matcher

An NLP-based resume screening system that reads PDF resumes, matches their skills with a job description and ranks the candidates.

## Features
- Upload many PDF resumes or one ZIP file
- Typo-tolerant skill matching using Minimum Edit Distance
- Skill aliases, for example "ml" means "machine learning"
- Name and organization extraction with spaCy NER
- Experience estimate from dates written in the resume
- Eligibility score with adjustable skill and experience weight
- Top 5 candidates, full ranking table and CSV download
- FastAPI endpoint for single-resume matching

## How It Works
PDF upload → Text extraction → Tokenization → Skill and entity extraction → Fuzzy matching → Eligibility score → Ranking

## Technologies
Python, spaCy, pdfplumber, pandas, Streamlit, FastAPI

## Installation
Python 3.10 to 3.12 is recommended.

```bash
git clone https://github.com/muhammadimran5016/resume-job-matcher.git
cd resume-job-matcher
python -m venv venv
venv\Scripts\activate        # Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
```

## Usage
```bash
streamlit run app.py         # web application
uvicorn api:app --reload     # optional API: http://127.0.0.1:8000/docs
jupyter notebook             # open resume_matcher.ipynb
```

## Project Structure
| File | Purpose |
|---|---|
| `parser.py` | Core NLP pipeline |
| `skills.py` | Skill dictionary and aliases |
| `app.py` | Streamlit interface |
| `api.py` | FastAPI backend |
| `resume_matcher.ipynb` | Data exploration and testing |
| `data/` | Sample resumes and job descriptions |

## Dataset
[Kaggle Resume Dataset](https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset)

## Testing
In a typo test on skill names, fuzzy matching at a 0.80 threshold recovered about 96% of misspelled names. This is not the accuracy of the full system. Precision, Recall and F1 on labelled resumes are still to be measured.

## Limitations
- Scanned PDFs are not supported
- Only skills listed in `skills.py` are detected
- Experience is an estimate
- The final hiring decision should be made by a person

## Team Members
- Muhammad Imran
- Yousra Amir
- Qurssam Fatima
- Aqsa Noor
- Zaid Azhar

## Course
Natural Language Processing,Department of Artificial Intelligence

## Future Work
- OCR support for scanned resumes
- Semantic skill matching using word embeddings
- A larger skill dictionary and education extraction
- Bulk screening endpoint in the API
- Support for Word documents
