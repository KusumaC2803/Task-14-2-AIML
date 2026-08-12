import pandas as pd

from parser import parse_resume


RESUME_FILE = "data/resume_data_for_ranking.csv"
GOLD_FILE = "data/gold_standard.csv"
OUTPUT_FILE = "outputs/gold_evaluation.csv"


def normalize_skill(skill):
    skill = str(skill).strip().lower()

    skill = skill.replace("-", " ")
    skill = skill.replace("_", " ")

    return " ".join(skill.split())


def read_gold_skills(value):
    if pd.isna(value) or not str(value).strip():
        return set()

    return {
        normalize_skill(skill)
        for skill in str(value).split("|")
        if skill.strip()
    }


def build_resume_text(row):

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


def evaluate():

    resumes = pd.read_csv(
        RESUME_FILE
    )

    gold = pd.read_csv(
        GOLD_FILE
    )

    total_tp = 0
    total_fp = 0
    total_fn = 0

    results = []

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

        true_positive = len(
            expected & predicted
        )

        false_positive = len(
            predicted - expected
        )

        false_negative = len(
            expected - predicted
        )

        total_tp += true_positive
        total_fp += false_positive
        total_fn += false_negative

        results.append({
            "row_number": row_number,
            "expected_count": len(expected),
            "predicted_count": len(predicted),
            "true_positive": true_positive,
            "false_positive": false_positive,
            "false_negative": false_negative
        })

    precision = (
        total_tp / (total_tp + total_fp)
        if total_tp + total_fp > 0
        else 0
    )

    recall = (
        total_tp / (total_tp + total_fn)
        if total_tp + total_fn > 0
        else 0
    )

    results_df = pd.DataFrame(
        results
    )

    results_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\n========== GOLD STANDARD EVALUATION ==========")

    print("Resumes evaluated:", len(gold))

    print("True positives:", total_tp)
    print("False positives:", total_fp)
    print("False negatives:", total_fn)

    print(
        "\nPrecision:",
        round(precision * 100, 2),
        "%"
    )

    print(
        "Recall:",
        round(recall * 100, 2),
        "%"
    )

    print(
        "\nResults saved to:",
        OUTPUT_FILE
    )


if __name__ == "__main__":
    evaluate()