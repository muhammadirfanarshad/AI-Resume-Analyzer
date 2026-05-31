# AI-Based Resume Analyzer with ATS Scoring and Job-Matching Recommendations

## Project Title

**AI-Based Resume Analyzer with ATS Scoring and Job-Matching Recommendations**

This is a Python semester project for a 5th-semester IT student. The project should be modern, presentable, and properly organized, while remaining realistic for an academic semester project.

## Project Overview

The application will help a user analyze one resume against a specific job description. The user will upload a resume, enter a target job title, paste a job description, and receive scores, skill comparisons, resume-section checks, ATS-related warnings, and improvement suggestions.

The application will be built with Python and Streamlit. It will use a free local AI model for semantic matching, so no paid AI API is required.

The first version will focus on guidance and analysis. It will not make hiring, rejection, or recruitment decisions.

## Project Goal

The main goal is to help students and job applicants evaluate whether their resume is suitable for a specific job.

The application should identify:

- How closely the resume matches the job description.
- Whether the resume appears ATS-friendly based on common resume-quality checks.
- Which required skills are present in the resume.
- Which required skills are missing from the resume.
- Whether important resume sections are available.
- What improvements the user can make.

The system must provide guidance only. It must not be used as an automatic hiring or rejection decision system.

## Target Users

- Students applying for internships or entry-level jobs.
- Fresh graduates preparing resumes for job applications.
- Job applicants who want to compare a resume with a specific job description.
- Academic evaluators reviewing the semester project.

## Technology Stack

| Purpose | Technology |
| --- | --- |
| Programming Language | Python |
| Web Interface | Streamlit |
| Local Database | SQLite |
| PDF Resume Text Extraction | pypdf |
| DOCX Resume Text Extraction | python-docx |
| Data Processing | pandas |
| Local AI Semantic Matching | sentence-transformers |
| Similarity Calculation | scikit-learn |
| PDF Report Generation | ReportLab |

The confirmed free local AI model is:

```text
sentence-transformers/all-MiniLM-L6-v2
```

The model will compare the meaning of the resume text and job description by generating embeddings and calculating cosine similarity. The model may require internet access during its first download, but after downloading it should run locally. The project must not require ChatGPT API, Gemini API, Claude API, or any other paid AI API.

## Included Features

### 1. Resume Upload

The user will be able to upload one resume at a time.

Supported formats:

- PDF
- DOCX

Rules:

- Unsupported file formats must be rejected.
- Maximum file size must be 5 MB.
- Only resumes with selectable text will be supported in the first version.

### 2. Job Information Input

The user must provide:

- Target job title.
- Job description.

The system must validate that both values are present before analysis starts. A very short job description should show a warning.

### 3. Resume Text Extraction

The system must:

- Extract text from PDF files.
- Extract text from DOCX files.
- Remove unnecessary blank lines.
- Detect unreadable or empty resume files.
- Show a clear error message when text extraction fails.

The first version will not include OCR, so scanned-image resumes may not work.

### 4. Candidate Information Extraction

The system should attempt to detect:

- Candidate name.
- Email address.
- Phone number.
- LinkedIn URL.
- GitHub URL.
- Portfolio URL.

Basic regular expressions and simple text rules are enough for the first version.

### 5. Resume Section Detection

The system must check whether the following resume sections exist:

- Contact Information.
- Professional Summary or Objective.
- Skills.
- Education.
- Work Experience.
- Projects.
- Certifications.

The system should also recognize common alternative section headings.

| Main Section | Alternative Headings |
| --- | --- |
| Professional Summary | Summary, Profile, Objective, Career Objective |
| Work Experience | Experience, Employment History, Professional Experience |
| Projects | Academic Projects, Personal Projects |
| Skills | Technical Skills, Core Skills, Core Competencies |

### 6. Skills Dataset

The application must include a local skills dataset in JSON format.

The dataset should contain common skills grouped into these categories:

- Programming languages.
- Frameworks.
- Web development.
- Mobile development.
- Databases.
- Cloud platforms.
- DevOps tools.
- AI and data-science tools.
- Design tools.
- Soft skills.

The initial dataset should be sufficient for a student project and easy to update later.

### 7. Skills Extraction and Matching

The system must:

- Extract recognized skills from the resume.
- Extract recognized required skills from the job description.
- Identify matched skills.
- Identify missing skills.
- Remove duplicate entries.
- Calculate Skills Match Score.

If no known skills are detected in the job description, the system should show a warning instead of calculating a misleading score.

### 8. Improvement Suggestions

The application must generate rule-based suggestions.

Example suggestions:

- Add a professional summary if it is missing.
- Add a Projects section if it is missing.
- Add a GitHub or portfolio URL if available.
- Add measurable achievements using numbers or percentages.
- Use standard section headings.
- Review missing job-related skills.
- Add missing contact information.
- Improve the resume if it is too short.

Important rule: the system must never advise the user to add false skills or fake experience.

Recommended wording:

```text
Docker is required for this job. Add it only if you have relevant experience.
```

Wording to avoid:

```text
Add Docker to your resume.
```

### 9. Results Dashboard

The results dashboard must display:

- Candidate name.
- Job title.
- Overall Match Score.
- Estimated ATS Compatibility Score.
- Skills Match Score.
- Resume Completeness Score.
- AI Semantic Similarity Score.
- Progress bar for each score.
- Matched skills.
- Missing skills.
- Available resume sections.
- Missing resume sections.
- ATS checks.
- ATS warnings.
- Improvement suggestions.

Suggested dashboard layout:

```text
[ Overall Match Score ] [ Estimated ATS Score ]
[ Skills Match Score  ] [ Completeness Score  ]
[ AI Semantic Similarity Score ]

Matched Skills
Missing Skills

Available Sections
Missing Sections

ATS Checks and Warnings

Suggestions
```

### 10. Previous Reports History

The application must save successful analysis results in SQLite.

The history feature should display:

- Candidate name.
- Resume filename.
- Job title.
- Overall Match Score.
- Estimated ATS Compatibility Score.
- Skills Match Score.
- Resume Completeness Score.
- AI Semantic Similarity Score.
- Matched skills.
- Missing skills.
- Suggestions.
- Analysis date and time.

The user should be able to view previous records. Deleting records can remain optional.

### 11. Downloadable PDF Report

The application must allow the user to download a PDF report.

The PDF report should include:

- Candidate name.
- Resume filename.
- Job title.
- Analysis date.
- Overall Match Score.
- Estimated ATS Compatibility Score.
- Skills Match Score.
- Resume Completeness Score.
- AI Semantic Similarity Score.
- Matched skills.
- Missing skills.
- Available sections.
- Missing sections.
- ATS checks and warnings.
- Suggestions.
- ATS score disclaimer.

## Score Definitions and Formulas

### Skills Match Score

The Skills Match Score measures how many required job skills are present in the resume.

Formula:

```text
Skills Match Score =
(Number of Matched Required Skills / Total Required Job Skills) × 100
```

If no known skills are detected in the job description, the system should show a warning and avoid calculating a misleading score.

### Resume Completeness Score

The Resume Completeness Score measures whether important resume sections are available.

| Resume Section | Points |
| --- | ---: |
| Contact Information | 15 |
| Professional Summary or Objective | 10 |
| Skills | 20 |
| Education | 15 |
| Work Experience | 20 |
| Projects | 15 |
| Certifications | 5 |
| **Total** | **100** |

The system should list both available resume sections and missing resume sections. Projects have meaningful weight because students may not have professional work experience.

### Estimated ATS Compatibility Score

The application must calculate an **Estimated ATS Compatibility Score**.

This score must never be described as an official ATS score. Different recruitment systems use different rules. This project only provides an estimate based on common resume-quality checks.

| ATS Check | Points |
| --- | ---: |
| Resume text extracted successfully | 15 |
| Email address found | 5 |
| Phone number found | 5 |
| Skills section found | 10 |
| Education section found | 10 |
| Experience section found | 10 |
| Standard section headings used | 10 |
| Relevant job keywords found | 20 |
| Suitable resume word count | 5 |
| Resume text appears readable | 5 |
| Measurable achievements found | 5 |
| **Total** | **100** |

Examples of measurable achievements:

```text
Improved system performance by 30%.
Developed 5 REST APIs.
Reduced processing time from 10 seconds to 4 seconds.
Managed a team of 4 developers.
```

### AI Semantic Similarity Score

The application must use this local AI model:

```text
sentence-transformers/all-MiniLM-L6-v2
```

The AI model should:

- Generate an embedding for the resume text.
- Generate an embedding for the job description.
- Compare both embeddings using cosine similarity.
- Convert the similarity result into a percentage.
- Return the AI Semantic Similarity Score.

Example:

```text
AI Semantic Similarity Score: 76%
```

This feature must run locally after the model is downloaded and must not require ChatGPT API, Gemini API, Claude API, or any paid API.

### Overall Match Score

The Overall Match Score combines the main project scores using fixed weights.

| Score | Weight |
| --- | ---: |
| Skills Match Score | 40% |
| AI Semantic Similarity Score | 30% |
| Estimated ATS Compatibility Score | 20% |
| Resume Completeness Score | 10% |
| **Total** | **100%** |

Formula:

```text
Overall Match Score =
(Skills Match Score × 0.40)
+ (AI Semantic Similarity Score × 0.30)
+ (Estimated ATS Compatibility Score × 0.20)
+ (Resume Completeness Score × 0.10)
```

## Progress Indicators

The project should include two types of progress indicators.

### Analysis Progress Indicator

Display progress while processing:

```text
Extracting resume text...
Detecting resume sections...
Extracting skills...
Calculating ATS score...
Running AI semantic analysis...
Generating suggestions...
Saving report...
Analysis completed.
```

### Score Progress Bars

After analysis, show progress bars for:

- Overall Match Score.
- Estimated ATS Compatibility Score.
- Skills Match Score.
- Resume Completeness Score.
- AI Semantic Similarity Score.

## Application Pages

### Page 1: Home

Display:

- Project name.
- Short explanation.
- Main benefits.
- Start Analysis button.

### Page 2: Analyze Resume

Display:

- Resume upload field.
- Target job-title field.
- Job-description text area.
- Analyze Resume button.
- Validation messages.
- Results dashboard after analysis.

### Page 3: Previous Reports

Display:

- Previous analysis records.
- Important score summary.
- Analysis date.
- Option to open report details.

### Page 4: About Project

Display:

- Project purpose.
- Technology stack.
- Local AI explanation.
- ATS disclaimer.
- Project limitations.

## Error Handling Requirements

| Scenario | Expected Behavior |
| --- | --- |
| No resume uploaded | Show validation message |
| Unsupported file format | Reject file and show message |
| Resume exceeds 5 MB | Reject file and show message |
| Empty PDF or DOCX | Show readable-text error |
| Corrupted resume file | Show processing error |
| No job title entered | Show validation message |
| Empty job description | Show validation message |
| Job description too short | Show warning |
| No recognized skills detected | Show warning |
| AI model fails to load | Show clear error message |
| Database fails to save report | Show warning without crashing |
| PDF report generation fails | Show clear error message |

## Privacy and Responsibility Notes

The application must display these notes:

```text
The ATS score is an estimated compatibility score. Different companies may use different ATS rules.

The AI analysis provides guidance only. It should not be used as an automatic hiring or rejection decision.

Only add missing skills to your resume if you genuinely have experience with them.

Resume data is processed locally and is not sent to a paid external AI service.
```

## Out-of-Scope Features

The following features must not be implemented in the first version:

- OCR for scanned-image resumes.
- Login and user registration.
- Google login.
- Social-media login.
- Password reset.
- Multiple user roles.
- Recruiter dashboard.
- Multiple resume ranking.
- Bulk resume upload.
- Automatic job applications.
- LinkedIn integration.
- Indeed integration.
- Job-portal integration.
- Real ATS platform integration.
- Online payments.
- Cloud deployment as a mandatory requirement.
- Paid ChatGPT API integration.
- Paid Gemini API integration.
- Paid Claude API integration.
- AI-generated fake resume content.
- Automatic resume rewriting.
- Cover-letter generation.
- Interview scheduling.
- Email sending.
- Mobile application.
- Multi-language support.
- Advanced analytics.
- Complex admin panel.

These features can be documented as future enhancements only.

## Constraints

1. The application will initially support English resumes only.
2. The resume must contain selectable text.
3. Scanned-image PDF files may not work because OCR is not included.
4. The AI model may require internet access during its first download.
5. After downloading the model, semantic analysis should work locally.
6. Skills matching depends on the local skills dataset.
7. The Estimated ATS Compatibility Score may differ from real company ATS systems.
8. This application is an educational project and not a recruitment-decision system.

## Future Enhancements

The following ideas may be considered after the first version is completed:

- OCR support for scanned resumes.
- Multiple resume ranking.
- Recruiter dashboard.
- User accounts.
- Cloud deployment.
- AI-assisted resume rewriting.
- Cover-letter suggestions.
- More advanced skill extraction.
- Additional job categories.
- Multi-language resume support.
- More detailed charts.
- Resume-template recommendations.
- Job-portal integration.

## Final Scope Confirmation

Module 1 finalizes the project scope only.

For this module:

- No application code should be implemented.
- No libraries should be installed.
- No full project structure should be created.
- No future module should be implemented early.

## Scope Confirmation Checklist

- [x] Project title is finalized.
- [x] Project goal is clearly defined.
- [x] Target users are listed.
- [x] Technology stack is confirmed.
- [x] Included features are documented.
- [x] Resume upload supports PDF and DOCX.
- [x] Job title and job-description inputs are included.
- [x] Candidate information extraction is included.
- [x] Resume-section detection is included.
- [x] Skills extraction and matching are included.
- [x] Resume Completeness Score is included.
- [x] Estimated ATS Compatibility Score is included.
- [x] AI Semantic Similarity Score is included.
- [x] Overall Match Score formula is included.
- [x] Progress bars are included.
- [x] Improvement suggestions are included.
- [x] SQLite history is included.
- [x] PDF report download is included.
- [x] Application pages are documented.
- [x] Error cases are documented.
- [x] ATS disclaimer is documented.
- [x] Privacy note is documented.
- [x] Out-of-scope features are clearly listed.
- [x] Constraints are documented.
- [x] Future enhancements are documented.
