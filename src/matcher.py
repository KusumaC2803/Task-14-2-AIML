def normalize_skill(skill):
    """Keep skill names consistent."""
    return (
        str(skill)
        .strip()
        .lower()
        .replace("-", " ")
    )


def calculate_match(required_skills, candidate_skills):
    """Compare candidate skills with job requirements."""

    required = {
        normalize_skill(skill)
        for skill in required_skills
        if str(skill).strip()
    }

    candidate = {
        normalize_skill(skill)
        for skill in candidate_skills
        if str(skill).strip()
    }

    if not required:
        return {
            "match_score": 0,
            "matched_skills": [],
            "missing_skills": [],
            "reason": "No required skills were found in the job description."
        }

    matched = sorted(required & candidate)
    missing = sorted(required - candidate)

    score = round(
        (len(matched) / len(required)) * 100,
        2
    )

    reason = (
        f"The candidate matches {len(matched)} "
        f"out of {len(required)} required skills."
    )

    if missing:
        reason += (
            " Missing skills: "
            + ", ".join(missing)
            + "."
        )

    return {
        "match_score": score,
        "matched_skills": matched,
        "missing_skills": missing,
        "reason": reason
    }