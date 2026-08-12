from parser import parse_resume, parse_job_description
from matcher import calculate_match


def run_verification():

    resume = """
    I am a Data Analyst with experience in Python,
    SQL, Pandas and Excel. I have also worked on
    Machine Learning projects.
    """

    job_description = """
    We are looking for a Data Analyst with experience
    in Python, SQL, Power BI, Excel and Machine Learning.
    """

    # Step 1: Parse resume
    resume_result = parse_resume(resume)

    candidate_skills = [
        item["skill"]
        for item in resume_result["skills"]
    ]

    # Step 2: Parse job description
    job_result = parse_job_description(
        job_description
    )

    required_skills = [
        item["skill"]
        for item in job_result["required_skills"]
    ]

    # Step 3: Calculate match
    match_result = calculate_match(
        required_skills,
        candidate_skills
    )

    # Step 4: Display complete result
    print("\n========== TASK 14 END-TO-END VERIFICATION ==========")

    print("\n1. Resume parsed successfully")
    print("Candidate skills:")
    for skill in candidate_skills:
        print("  -", skill)

    print("\n2. Job description parsed successfully")
    print("Required skills:")
    for skill in required_skills:
        print("  -", skill)

    print("\n3. Matching completed")

    print("\nMatched skills:")
    for skill in match_result["matched_skills"]:
        print("  +", skill)

    print("\nMissing skills:")
    for skill in match_result["missing_skills"]:
        print("  -", skill)

    print("\nMatch score:")
    print(
        "  ",
        match_result["match_score"],
        "%"
    )

    print("\nExplanation:")
    print(
        "  ",
        match_result["reason"]
    )

    print("\n========== VERIFICATION COMPLETE ==========")


if __name__ == "__main__":
    run_verification()