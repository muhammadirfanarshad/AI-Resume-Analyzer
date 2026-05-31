# AI-Based Resume Analyzer

## Local Environment Setup Guide

### 1. Prerequisites

- Python 3.13.7 for this project setup
- Terminal or Command Prompt
- Internet access during the initial dependency installation

### 2. Open the Project Folder

```bash
cd path/to/resume-analyzer
```

Example for this machine:

```bash
cd /Users/Apple/Desktop/Personal/AI-Resume-Analyzer
```

### 3. Create the Virtual Environment

#### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

#### Windows Command Prompt

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

### 4. Install Dependencies

```bash
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
```

### 5. Verify the Environment

```bash
python --version
python -m pip --version
python -m pip check
```

The Python and pip paths should point to the `.venv` folder.

### 6. Deactivate the Environment

```bash
deactivate
```

### 7. Important Notes

- Always activate `.venv` before working on the project.
- SQLite is included with Python and does not require separate installation.
- The local AI model will be downloaded when the semantic-analysis module is implemented.
- The first AI-model download will require internet access.
- After downloading the model, semantic comparison can run locally.
- Do not upload `.venv`, local databases, or generated reports to Git.
- Do not install paid AI API packages for this project.
