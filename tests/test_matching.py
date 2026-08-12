from src.matcher import calculate_match


def test_full_match():

    result = calculate_match(
        ["Python", "SQL"],
        ["Python", "SQL"]
    )

    assert result["match_score"] == 100
    assert len(result["missing_skills"]) == 0


def test_partial_match():

    result = calculate_match(
        ["Python", "SQL", "Power BI"],
        ["Python", "SQL"]
    )

    assert result["match_score"] == 66.67
    assert "power bi" in result["missing_skills"]


def test_no_match():

    result = calculate_match(
        ["Python", "SQL"],
        ["Java"]
    )

    assert result["match_score"] == 0


def test_empty_job():

    result = calculate_match(
        [],
        ["Python"]
    )

    assert result["match_score"] == 0
    assert result["matched_skills"] == []