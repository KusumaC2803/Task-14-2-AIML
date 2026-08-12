import pandas as pd
from collections import Counter

from parser import parse_resume


RESUME_FILE = "data/resume_data_for_ranking.csv"
GOLD_FILE = "data/gold_standard.csv"


def normalize_skill(skill):
    """Keep skill names consistent for comparison."""

    return (
        str(skill)
        .strip()
        .lower()
        .replace("-", " ")
        .replace("_", " ")
    )


def read_gold_skills(value):
    """Read skills separated by | from gold_standard.csv."""

    if pd.isna(value) or not str(value).strip():
        return set()

    return {
        normalize_skill(skill)
        for skill in str(value).split("|")
        if skill.strip()
    }


def build_resume_text(row):
    """Build the same resume text used by the parser."""

    fields = [
        "career_objective",
        "responsibilities",
        "job_position_name",
        "responsibilities.1"
    ]

    parts = []

    for field in fields:

        value = row.get(field)

        if pd.notna(value):
            parts.append(str(value))

    return " ".join(parts)


def main():

    resumes = pd.read_csv(
        RESUME_FILE
    )

    gold = pd.read_csv(
        GOLD_FILE
    )

    false_positive_counter = Counter()
    false_negative_counter = Counter()

    print("\n========== ERROR ANALYSIS ==========")

    for _, gold_row in gold.iterrows():

        row_number = int(
            gold_row["row_number"]
        )

        resume = resumes.iloc[row_number]

        text = build_resume_text(
            resume
        )

        expected = read_gold_skills(
            gold_row["expected_skills"]
        )

        parsed = parse_resume(text)

        predicted = {
            normalize_skill(item["skill"])
            for item in parsed["skills"]
        }

        false_positives = predicted - expected
        false_negatives = expected - predicted

        false_positive_counter.update(
            false_positives
        )

        false_negative_counter.update(
            false_negatives
        )

    print("\n========== TOP FALSE POSITIVES ==========")

    if false_positive_counter:

        for skill, count in (
            false_positive_counter.most_common(30)
        ):
            print(
                f"{skill}: {count}"
            )

    else:
        print("No false positives found.")

    print("\n========== FALSE NEGATIVES ==========")

    if false_negative_counter:

        for skill, count in (
            false_negative_counter.most_common(30)
        ):
            print(
                f"{skill}: {count}"
            )

    else:
        print("No false negatives found.")


if __name__ == "__main__":
    main()