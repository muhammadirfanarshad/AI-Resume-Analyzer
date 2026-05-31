# Project Demonstration Guide

This guide prepares the live project demonstration for teacher evaluation.

Recommended demo duration: **8 to 12 minutes**

---

## Before You Start

1. Activate the virtual environment:

```bash
source .venv/bin/activate
```

2. Start the application:

```bash
streamlit run app.py
```

3. Prepare these demo files:

| Item | Path |
| --- | --- |
| Sample resume | `tests/sample_resumes/complete_resume.docx` |
| Sample job description | `demonstration/sample_job_description.txt` |
| Alternate resume (optional) | `tests/sample_resumes/almost_no_matching_skills.docx` |

4. Confirm tests pass:

```bash
python -m pytest -q
```

5. Optional: delete `data/resume_analyzer.db` before the demo if you want a clean Previous Reports history.

---

## Recommended Demo Inputs

**Target Job Title**

```text
Junior Python Developer
```

**Sample Resume**

Use `tests/sample_resumes/complete_resume.docx`.

**Sample Job Description**

Open `demonstration/sample_job_description.txt` and paste the full text into the job description field.

---

## Demonstration Flow

### Step 1. Explain the Project Problem

**What to say**

- Many students apply with the same resume for different jobs.
- It is difficult to know whether a resume matches a specific job description.
- This project analyzes one resume against one job and gives guidance only.
- It does not make hiring or rejection decisions.

**Where to show**

- Open the **Home** page first.
- Briefly mention the main features and responsibility notes.

---

### Step 2. Upload a Sample Resume

**What to do**

1. Open **Analyze Resume**.
2. Upload `tests/sample_resumes/complete_resume.docx`.

**What to say**

- The app accepts PDF and DOCX files up to 5 MB.
- Only resumes with selectable text are supported in this version.

---

### Step 3. Paste a Sample Job Description

**What to do**

1. Enter the job title: `Junior Python Developer`
2. Paste the contents of `demonstration/sample_job_description.txt`

**What to say**

- Both job title and job description are required before analysis starts.
- A short job description shows a warning, but a detailed one gives better matching results.

---

### Step 4. Run Analysis

**What to do**

1. Click **Analyze Resume**
2. Point to the progress indicator while the pipeline runs

**What to say**

- The application extracts resume text, detects sections, compares skills, calculates scores, runs local semantic analysis, and generates suggestions.
- The first semantic analysis may download the local AI model once.

---

### Step 5. Explain Each Score

**Where to show**

- Scroll through **Analysis Results** and **Score Summary**

**What to say**

| Score | Explanation |
| --- | --- |
| Overall Match Score | Weighted final score: 40% skills, 30% semantic similarity, 20% ATS estimate, 10% completeness |
| Estimated ATS Compatibility Score | Checklist-based estimate, not an official ATS score |
| Skills Match Score | Percentage of required job skills found in the resume |
| Resume Completeness Score | Weighted score based on standard resume sections |
| AI Semantic Similarity Score | Local meaning-based comparison between resume and job description |

Also show the **Score Progress Bars** and, if available, the **Overall Match Score Breakdown**.

---

### Step 6. Show Matched and Missing Skills

**Where to show**

- **Skills Analysis** section

**What to say**

- Matched skills show what the resume already covers.
- Missing skills show gaps against the job description.
- The app uses responsible wording: add missing skills only if you genuinely have experience with them.

Optional contrast demo:

- Re-run analysis with `tests/sample_resumes/almost_no_matching_skills.docx` to show low skill overlap.

---

### Step 7. Show Suggestions

**Where to show**

- **Improvement Suggestions**
- **ATS Checks and Warnings**
- **Resume Sections**

**What to say**

- Suggestions are rule-based and sorted by priority.
- The app never advises adding false skills or fake experience.
- Section detection helps explain completeness and ATS-related warnings.

---

### Step 8. Open the History Page

**What to do**

1. Scroll to **Report Actions**
2. Click **Save Analysis Report**
3. Open **Previous Reports** from the sidebar

**What to say**

- Successful analyses can be saved locally in SQLite.
- The summary table shows previous reports with key scores and dates.
- Select a report to view stored details.

---

### Step 9. Download the Report

**What to do**

1. Return to **Analyze Resume** or stay on **Previous Reports**
2. Click **Download PDF Report**
3. Open the downloaded PDF

**What to say**

- The PDF includes scores, skills, sections, warnings, suggestions, and disclaimers.
- Reports are generated in memory using ReportLab.

---

### Step 10. Explain the Free Local AI Model

**What to say**

- The project uses `sentence-transformers/all-MiniLM-L6-v2`
- It runs locally after the first download
- No paid ChatGPT, Gemini, or Claude API is required
- Resume data is processed locally for this educational project

**Where to show**

- **About Project** page
- AI Semantic Similarity Score caption on the results dashboard

---

### Step 11. Mention Limitations

**What to say**

- English resumes with selectable text only
- Scanned-image PDF files are not supported because OCR is not included
- ATS score is an estimate, not an official ATS result
- Skills matching depends on the local `data/skills.json` dataset
- The application provides guidance only

**Where to show**

- **About Project**
- **Important Notes and Responsible Use** expander on the results page

---

## Quick Recovery Tips

| Issue | What to do |
| --- | --- |
| Validation error | Confirm resume file, job title, and job description are filled in |
| Model download delay | Explain that the first semantic analysis may take longer |
| Empty Previous Reports | Save a report from the Analyze Resume page first |
| PDF download issue | Re-run analysis and try again from Report Actions |

---

## Suggested Closing Statement

"This project helps users compare one resume with one job description using local Python processing, SQLite history, and downloadable reports. It is designed as an educational guidance tool, not an automatic recruitment system."

---

## Related Documents

- `README.md` — installation and run instructions
- `PROJECT_SCOPE.md` — formulas, scope, and constraints
- `PROJECT_STRUCTURE.md` — code organization
- `SETUP.md` — environment setup
