# Intelligent Resume Parser & Job Matcher

**An NLP-based resume screening system that finds the right candidate faster.**  
It reads hundreds of PDF resumes, compares skills with your job description and handles spelling mistakes.  
It also checks each candidate's experience and ranks the best ones with a clear reason for every score.


## Table of Contents
- [Overview](#overview)
- [Features](#features)
- [How It Works](#how-it-works)
- [NLP Techniques](#nlp-techniques)
- [Technologies](#technologies)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Scoring Method](#scoring-method)
- [Dataset](#dataset)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [Limitations](#limitations)
- [Future Work](#future-work)
- [Team Members](#team-members)
- [Support](#support)

## Overview
Recruiters often receive hundreds of resumes for one vacancy. Reading them by hand is slow and can be inconsistent, and simple keyword search misses misspelled skills. This project screens resumes automatically and shows a clear reason for every score. It supports the hiring decision but does not replace human judgement.

## Features
- Upload many PDF resumes or one ZIP file
- Typo-tolerant skill matching
- Skill aliases, for example "ml" means "machine learning"
- Name and organization extraction
- Experience estimate from dates in the resume
- Adjustable skill weight and minimum eligibility
- Top 5 candidates with matched and missing skills
- Full ranking table with CSV download
- FastAPI endpoint for single-resume matching

## How It Works
```
Resume PDFs + Job Description
        ↓
Text Extraction
        ↓
Tokenization
        ↓
Skill and Entity Extraction
        ↓
Fuzzy Matching
        ↓
Eligibility Score
        ↓
Ranking and Top 5
```

## NLP Techniques
| Technique | Purpose |
|---|---|
| Tokenization | Splits text into words and keeps C++ and .NET intact |
| N-grams | Finds skills made of two or three words |
| Named Entity Recognition | Finds names and organizations (spaCy `en_core_web_sm`) |
| Alias mapping | Links short forms to full skill names |
| Minimum Edit Distance | Matches misspelled skills |
| Regular expressions | Estimates experience |

Stop-word removal and lemmatization are demonstrated in the notebook.

## Technologies
- Python
- spaCy
- pdfplumber
- pandas
- Streamlit
- FastAPI
- Jupyter Notebook

## Project Structure
```
intelligent-resume-job-matcher/
├── app.py                  # Streamlit web application
├── api.py                  # FastAPI backend
├── parser.py               # Core NLP pipeline
├── skills.py               # Skill dictionary and aliases
├── resume_matcher.ipynb    # Data exploration and testing
├── requirements.txt        # Dependencies
├── job_descriptions.txt    # Sample job descriptions by field
├── .streamlit/             # Theme settings
└── data/                   # Resumes and sample files
```

## Installation
Python 3.10 to 3.12 is recommended.

```bash
git clone https://github.com/muhammadimran5016/intelligent-resume-job-matcher.git
cd intelligent-resume-job-matcher
python -m venv venv
venv\Scripts\activate        # Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
```

## Usage
Start the web application:
```bash
streamlit run app.py
```
Then:
1. Open **Screen Resumes** from the sidebar.
2. Upload PDF resumes or a ZIP file.
3. Enter the job description with its required skills.
4. Set experience, skills weight and minimum eligibility.
5. Click **Screen Candidates**.

Optional API (documentation at `http://127.0.0.1:8000/docs`):
```bash
uvicorn api:app --reload
```

## Scoring Method
`Similarity = 1 − (edit distance ÷ length of longer word)`

| Case | Credit |
|---|---|
| Exact match | 1.0 |
| Similarity 0.80 or higher | Similarity value |
| Similarity below 0.80 | 0 |
| Skills of 3 characters or fewer | Exact match only |

`Eligibility = weight × skill score + (1 − weight) × experience score`

If no experience is required, only the skill score is used.

## Dataset
[Kaggle Resume Dataset](https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset), with 25 sample PDF resumes used for testing.

## Testing
In a typo test on skill names, fuzzy matching at a 0.80 threshold recovered about 96% of misspelled names. This is not the accuracy of the full system. Precision, Recall and F1 on labelled resumes are still to be measured.

## Troubleshooting
| Problem | Solution |
|---|---|
| `python` not found on Windows | Use `py` instead |
| Scripts are disabled in PowerShell | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` |
| A skill is not detected | Add it to `skills.py` and restart the app |
| No text found in a PDF | The PDF is scanned; use a text-based PDF |

## Limitations
- Scanned PDFs are not supported
- Only skills listed in `skills.py` are detected
- Experience is an estimate
- Name detection can make mistakes

## Future Work
- OCR support for scanned resumes
- Semantic matching using word embeddings
- Larger skill dictionary and education extraction
- Bulk screening endpoint in the API
- Support for Word documents

## Team Members
- Muhammad Imran
- Yousra Amir
- Qurssam Fatima
- Aqsa Noor
- Zaid Azhar

## Support
If you find this project useful, please give it a star ⭐ and report any problem in the Issues tab.