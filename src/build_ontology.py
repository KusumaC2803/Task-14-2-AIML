import ast
import pandas as pd
import re


RESUME_FILE = "data/resume_data_for_ranking.csv"
ONET_FILE = "data/essential_skills.csv"
OUTPUT_FILE = "data/skills_ontology.csv"


# Words that are too generic to be useful
# as individual job-matching skills.
GENERIC_TERMS = {
    "skill",
    "skills",
    "experience",
    "work",
    "working",
    "development",
    "management",
    "analysis",
    "analytical",
    "communication",
    "training",
    "quality",
    "research",
    "testing",
    "leadership",
    "organization",
    "organizational",
    "professional",
    "business",
    "team",
    "reporting",
    "responsibility",
    "responsibilities",
    "performance",
    "support",
    "application",
    "applications",
    "system",
    "systems",
    "project",
    "projects",
}


def normalize_skill(skill):
    """Convert a skill into a consistent searchable form."""

    skill = str(skill).strip().lower()

    skill = skill.replace("-", " ")

    skill = re.sub(
        r"[^a-z0-9+#.\s]",
        "",
        skill
    )

    skill = re.sub(
        r"\s+",
        " ",
        skill
    )

    return skill.strip()


def read_skill_list(value):
    """Convert list-like text from the CSV into a Python list."""

    if pd.isna(value):
        return []

    try:
        result = ast.literal_eval(str(value))

        if isinstance(result, list):
            return [
                str(skill).strip()
                for skill in result
                if str(skill).strip()
            ]

    except (ValueError, SyntaxError):
        pass

    return []


def is_useful_skill(skill):
    """Remove empty and overly generic terms."""

    normalized = normalize_skill(skill)

    if not normalized:
        return False

    if normalized in GENERIC_TERMS:
        return False

    # Avoid very short generic terms.
    if len(normalized) <= 2:
        return False

    return True


def build_ontology():

    resumes = pd.read_csv(
        RESUME_FILE
    )

    onet = pd.read_csv(
        ONET_FILE
    )

    # ==========================================
    # 1. Skills from the real resume dataset
    # ==========================================

    resume_skills = []

    for value in resumes["skills"]:

        skills = read_skill_list(value)

        resume_skills.extend(skills)

    resume_records = []

    for skill in resume_skills:

        if is_useful_skill(skill):

            resume_records.append({
                "skill": skill,
                "normalized_skill": normalize_skill(skill),
                "source": "Resume Dataset"
            })

    resume_df = pd.DataFrame(
        resume_records
    )

    # ==========================================
    # 2. O*NET reference skills
    # ==========================================

    onet_records = []

    for skill in onet["Element Name"].dropna():

        skill = str(skill).strip()

        if is_useful_skill(skill):

            onet_records.append({
                "skill": skill,
                "normalized_skill": normalize_skill(skill),
                "source": "O*NET"
            })

    onet_df = pd.DataFrame(
        onet_records
    )

    # ==========================================
    # 3. Combine sources
    # ==========================================

    ontology = pd.concat(
        [
            resume_df,
            onet_df
        ],
        ignore_index=True
    )

    # ==========================================
    # 4. Prefer resume vocabulary when the same
    #    normalized skill occurs in both sources
    # ==========================================

    ontology["source_priority"] = ontology[
        "source"
    ].map({
        "Resume Dataset": 1,
        "O*NET": 2
    })

    ontology = ontology.sort_values(
        "source_priority"
    )

    ontology = ontology.drop_duplicates(
        subset=["normalized_skill"],
        keep="first"
    )

    ontology = ontology.drop(
        columns=["source_priority"]
    )

    ontology = ontology.sort_values(
        "normalized_skill"
    ).reset_index(drop=True)

    # ==========================================
    # 5. Save
    # ==========================================

    ontology.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\n========== ONTOLOGY BUILD ==========")

    print(
        "Resume dataset rows:",
        len(resumes)
    )

    print(
        "Ontology skills:",
        len(ontology)
    )

    print(
        "Unique normalized skills:",
        ontology["normalized_skill"].nunique()
    )

    print("\nImportant skills:")

    examples = [
        "python",
        "sql",
        "java",
        "machine learning",
        "powerbi",
        "tableau",
        "docker",
        "javascript",
        "hadoop",
        "spark",
        "django",
        "pandas",
        "numpy",
        "html",
        "css",
        "c++"
    ]

    for example in examples:

        normalized = normalize_skill(
            example
        )

        if normalized in set(
            ontology["normalized_skill"]
        ):
            print("✓", example)

    print(
        "\nSaved to:",
        OUTPUT_FILE
    )


if __name__ == "__main__":
    build_ontology()