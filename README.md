# AI-Based Resume Analyzer with ATS Scoring and Job-Matching Recommendations

A Python semester project that helps students and job applicants compare one resume against a specific job description. The application provides multiple scores, skills analysis, ATS-related warnings, improvement suggestions, saved report history, and downloadable PDF reports.

This project is for guidance only. It does not make hiring or rejection decisions.

---

## Project Overview

Upload a resume in PDF or DOCX format, enter a target job title, paste a job description, and review how closely the resume matches the role. The analyzer extracts resume text locally, detects resume sections, compares required job skills, estimates ATS compatibility, runs local semantic similarity analysis, and generates responsible improvement suggestions.

All analysis runs on your machine after setup. No paid AI API is required.

---

## Main Features

- Resume upload for PDF and DOCX files up to 5 MB
- Job title and job description validation
- Candidate contact extraction
- Resume section detection
- Skills matching with matched and missing job skills
- Five scores:
  - Overall Match Score
  - Estimated ATS Compatibility Score
  - Skills Match Score
  - Resume Completeness Score
  - AI Semantic Similarity Score
- Rule-based improvement suggestions
- Streamlit results dashboard with progress indicators
- SQLite report history on the Previous Reports page
- Downloadable PDF analysis reports
- Central error handling and responsibility disclaimers

---

## Technology Stack

| Purpose | Technology |
| --- | --- |
| Programming Language | Python 3.13+ |
| Web Interface | Streamlit |
| Local Database | SQLite |
| PDF Text Extraction | pypdf |
| DOCX Text Extraction | python-docx |
| Data Processing | pandas |
| Local AI Matching | sentence-transformers |
| Similarity Calculation | scikit-learn |
| PDF Report Generation | ReportLab |
| Automated Testing | pytest |

---

## Installation Steps

### 1. Prerequisites

- Python 3.13 or newer
- Terminal or Command Prompt
- Internet access for the first dependency and AI model download

### 2. Open the Project Folder

```bash
cd path/to/AI-Resume-Analyzer
```

### 3. Create and Activate the Virtual Environment

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
```

### 5. Verify the Environment

```bash
python --version
python -m pip check
python -m pytest -q
```

For additional setup notes, see `SETUP.md`.

---

## Run Command

Start the Streamlit application with:

```bash
streamlit run app.py
```

Then open the local URL shown in the terminal, usually `http://localhost:8501`.

Suggested first test:

1. Open **Analyze Resume**
2. Upload a sample file from `tests/sample_resumes/`
3. Enter a job title such as `Junior Python Developer`
4. Paste a detailed job description with required skills
5. Click **Analyze Resume**

---

## Folder Structure

```text
AI-Resume-Analyzer/
├── app.py                      Main Streamlit application
├── config.py                   Shared configuration and disclaimers
├── requirements.txt            Python dependencies
├── PROJECT_SCOPE.md            Project scope and score formulas
├── PROJECT_STRUCTURE.md        Detailed file and folder guide
├── SETUP.md                      Environment setup guide
├── modules/                    Feature modules
├── data/
│   ├── skills.json             Local skills dataset
│   └── resume_analyzer.db      SQLite database created after saving reports
├── reports/
│   └── generated_reports/      Optional local PDF output folder
└── tests/
    ├── sample_resumes/         Sample PDF and DOCX files for testing
    └── test_*.py               Automated test files
```

For a full module-by-module explanation, see `PROJECT_STRUCTURE.md`.

---

## AI Model Explanation

The project uses this free local model:

```text
sentence-transformers/all-MiniLM-L6-v2
```

The model generates embeddings for the resume text and job description, compares them with cosine similarity, and converts the result into the AI Semantic Similarity Score. The first analysis may download the model from the internet. After that, semantic matching runs locally without a paid ChatGPT, Gemini, or Claude API.

---

## ATS Score Disclaimer

The Estimated ATS Compatibility Score is not an official ATS score. Different companies may use different ATS rules. The score is based on common resume-quality checks such as contact details, section headings, keyword presence, readability, and measurable achievements.

---

## Known Limitations

- English resumes with selectable text are supported in this version
- Scanned-image PDF files are not supported because OCR is not included
- Skills matching depends on the local `data/skills.json` dataset
- The application provides guidance only and does not represent a real hiring decision
- Only add missing skills to your resume if you genuinely have experience with them

---

## Future Improvements

- OCR support for scanned resumes
- Multiple resume ranking
- Recruiter dashboard and user accounts
- Cloud deployment
- AI-assisted resume rewriting
- Cover-letter suggestions
- Additional job categories and multi-language support

See `PROJECT_SCOPE.md` for the complete scope and excluded features.

---

## Project Demonstration

For the teacher evaluation demo script, sample inputs, and step-by-step talking points, see `DEMONSTRATION.md`.

Before submitting the project, complete `SUBMISSION_CHECKLIST.md`.
# AI-Resume-Analyzer
