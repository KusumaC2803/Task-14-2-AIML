from parser import parse_resume, parse_job_description
from matcher import calculate_match


resume = """
I am a Data Analyst with experience in Python,
SQL, Pandas, Excel and Machine Learning.
I have also worked on data visualization.
"""

job_description = """
We are looking for a Data Analyst with experience
in Python, SQL, Power BI, Excel and Machine Learning.
"""


# Parse candidate resume
resume_result = parse_resume(resume)

candidate_skills = [
    item["skill"]
    for item in resume_result["skills"]
]


# Parse job description
job_result = parse_job_description(job_description)

required_skills = [
    item["skill"]
    for item in job_result["required_skills"]
]


# Calculate match
result = calculate_match(
    required_skills,
    candidate_skills
)


print("\n========== PLACE MUX MATCHING DEMO ==========")

print("\nCandidate skills:")
for skill in candidate_skills:
    print("  ✓", skill)

print("\nJob requirements:")
for skill in required_skills:
    print("  •", skill)

print("\nMatched skills:")
for skill in result["matched_skills"]:
    print("  ✓", skill)

print("\nMissing skills:")
for skill in result["missing_skills"]:
    print("  ✗", skill)

print("\nMatch score:")
print(" ", result["match_score"], "%")

print("\nWhy?")
print(" ", result["reason"])