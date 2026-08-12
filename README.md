# Task 14 — End-to-End Status Tracking & Parsing

## Project: PlaceMux Skill Parsing and Matching

This project implements the intelligence layer for parsing resume and job-description text into a normalized skill ontology and generating an explainable candidate-job match.

The main focus of this task is:

- Resume skill parsing
- Job description skill parsing
- Skill normalization
- Skill ontology creation
- Candidate-job matching
- Explainable match scores
- Basic evaluation using real resume data
- FastAPI-based inference
- Unit and API testing

---

## 1. Project Flow

Resume
   |
   v
Text Parsing
   |
   v
Skill Extraction
   |
   v
Skill Normalization
   |
   v
Skill Ontology
   |
   +------------------+
   |                  |
   v                  v
Candidate Skills    Job Skills
   |                  |
   +--------+---------+
            |
            v
       Skill Matching
            |
            v
      Match Score
            |
            v
 Matched / Missing Skills
            |
            v
      Explanation

---

## 2. Dataset

The project uses a real resume dataset containing 9,544 resume records.

The dataset contains fields related to:

- Resume information
- Skills
- Job position
- Responsibilities
- Required skills
- Related job skills

An O*NET skills dataset is also used as a supporting occupational skill reference.

The final ontology combines the resume skill vocabulary with the O*NET reference while removing overly generic terms.

---

## 3. Main Components

### `src/build_ontology.py`

Creates the normalized skill ontology from the resume dataset and O*NET reference.

### `src/parser.py`

Extracts skills from resume and job-description text.

It also handles common variations such as:

- PowerBi / Power BI
- Machine-Learning / Machine Learning
- JS / JavaScript
- sklearn / scikit-learn

### `src/matcher.py`

Compares candidate skills with job requirements.

The score is calculated using:

Matched required skills / Total required skills × 100

The output also contains:

- Matched skills
- Missing skills
- Match score
- Plain-English explanation

### `src/evaluate_gold.py`

Evaluates the parser against a manually reviewed sample of real resumes.

### `src/verify_pipeline.py`

Runs one complete resume → job → parsing → matching example.

### `api/app.py`

Provides FastAPI endpoints for:

- Resume parsing
- Job-description parsing
- Candidate-job matching

---

## 4. API Endpoints

### Home

`GET /`

Checks whether the API is running.

### Resume Parsing

`POST /parse/resume`

Extracts skills from resume text.

### Job Parsing

`POST /parse/job`

Extracts required skills from a job description.

### Matching

`POST /match`

Accepts a resume and job description and returns:

- Candidate skills
- Required skills
- Matched skills
- Missing skills
- Match score
- Explanation

---

## 5. Example

### Resume

I have experience with Python, SQL, Pandas and Excel.

### Job Description

Looking for Python, SQL, Power BI and Excel.

### Output

Matched skills:

- Python
- SQL
- Excel

Missing skill:

- Power BI

The system provides the match score along with the reason instead of returning only a number.

---

## 6. Evaluation Approach

The initial parser evaluation showed that the original dataset `skills` field could not always be treated as complete ground truth for the text supplied to the parser.

A diagnostic step was therefore performed to identify this mismatch.

A manually reviewed gold-standard sample was then created using real resume records. Expected skills were based on the actual text given to the parser.

The evaluation measures:

- True positives
- False positives
- False negatives
- Precision
- Recall

This makes the evaluation more representative of the actual parsing task.

---

## 7. Testing

The project contains tests for:

- Resume parsing
- Empty input
- Skill matching
- Full matches
- Partial matches
- No-match cases
- API endpoints
- Empty API requests

Run:

```bash
python -m pytest -v