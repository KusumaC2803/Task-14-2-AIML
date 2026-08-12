import pandas as pd
import re


ONTOLOGY_FILE = "data/skills_ontology.csv"


# Common variations found in resumes and job descriptions.
ALIASES = {
    "powerbi": "power bi",
    "power bi": "power bi",
    "power-bi": "power bi",

    "machine learning": "machine learning",
    "machine-learning": "machine learning",
    "ml": "machine learning",

    "javascript": "javascript",
    "java script": "javascript",
    "js": "javascript",

    "postgres": "postgresql",
    "postgresql": "postgresql",

    "rest api": "rest api",
    "rest-api": "rest api",

    "scikit learn": "scikit-learn",
    "scikit-learn": "scikit-learn",
    "sklearn": "scikit-learn",

    "api integration": "api integration",
    "performance optimization": "performance optimization",
    "code quality": "code quality",
    "data pipeline design": "data pipeline design",
}


# Generic words that should not be treated as
# standalone skills during matching.
IGNORED_SKILLS = {
    "engineer",
    "engineering",
    "analyst",
    "scientist",
    "developer",
    "development",
    "integration",
    "optimization",
    "requirement",
    "requirements",
    "database",
    "documentation",
    "functional",
    "reliable",
    "fast",
    "office",
    "strategy",
    "sales",
    "marketing",
    "communication",
    "quality",
    "support",
    "analysis",
    "analytics",
}


def normalize_text(text):
    """Normalize text for simple phrase matching."""

    text = str(text).lower()

    text = text.replace("&", " and ")
    text = text.replace("/", " ")
    text = text.replace("-", " ")

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


def normalize_skill(skill):
    """Normalize a skill name."""

    skill = normalize_text(skill)

    if skill in ALIASES:
        return ALIASES[skill]

    return skill


def load_ontology():

    df = pd.read_csv(
        ONTOLOGY_FILE
    )

    df = df.dropna(
        subset=[
            "skill",
            "normalized_skill"
        ]
    )

    return df


def parse_skills(text):

    if not text or not str(text).strip():
        return []

    text = normalize_text(text)

    ontology = load_ontology()

    found = {}

    for _, row in ontology.iterrows():

        original = str(
            row["skill"]
        ).strip()

        skill = normalize_skill(
            original
        )

        if not skill:
            continue

        # Ignore generic standalone words.
        if (
            skill in IGNORED_SKILLS
            and " " not in skill
        ):
            continue

        # Avoid very short terms.
        if len(skill) <= 2:
            continue

        pattern = (
            r"(?<!\w)"
            + re.escape(skill)
            + r"(?!\w)"
        )

        if re.search(
            pattern,
            text
        ):
            found[skill] = original

    # Add important multi-word skills when
    # they appear directly in the text.
    for alias, normalized in ALIASES.items():

        if alias == normalized:
            continue

        if (
            normalized in IGNORED_SKILLS
            and " " not in normalized
        ):
            continue

        pattern = (
            r"(?<!\w)"
            + re.escape(
                normalize_text(alias)
            )
            + r"(?!\w)"
        )

        if re.search(
            pattern,
            text
        ):
            found[normalized] = normalized

    return [
        {
            "skill": skill,
            "name": name
        }
        for skill, name
        in sorted(found.items())
    ]


def parse_resume(resume_text):

    return {
        "type": "resume",
        "skills": parse_skills(
            resume_text
        )
    }


def parse_job_description(job_text):

    return {
        "type": "job_description",
        "required_skills": parse_skills(
            job_text
        )
    }


if __name__ == "__main__":

    sample = """
    Data Analyst with experience in Python, SQL,
    Power BI, Pandas and Machine Learning.
    """

    result = parse_resume(sample)

    print("Parsed skills:")

    for skill in result["skills"]:
        print(
            "-",
            skill["name"],
            "->",
            skill["skill"]
        )