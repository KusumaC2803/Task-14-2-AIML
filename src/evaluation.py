import ast
import pandas as pd

from parser import parse_resume


DATA_FILE = "data/resume_data_for_ranking.csv"
OUTPUT_FILE = "outputs/evaluation_results.csv"

SAMPLE_SIZE = 100


def read_skill_list(value):
    """Convert the dataset skill field into a Python list."""

    if pd.isna(value):
        return []

    try:
        result = ast.literal_eval(str(value))

        if isinstance(result, list):
            return [
                str(skill).strip().lower()
                for skill in result
                if str(skill).strip()
            ]

    except (ValueError, SyntaxError):
        pass

    return []


def normalize_skill(skill):
    """Use the same normalization used by the matcher."""

    return (
        str(skill)
        .strip()
        .lower()
        .replace("-", "_")
        .replace(" ", "_")
    )


def build_resume_text(row):
    """Build parser input from resume text fields."""

    fields = [
        "career_objective",
        "responsibilities",
        "job_position_name",
        "responsibilities.1",
    ]

    parts = []

    for field in fields:
        value = row.get(field)

        if pd.notna(value):
            parts.append(str(value))

    return " ".join(parts)


def evaluate():

    df = pd.read_csv(DATA_FILE)

    # Use a fixed sample so results are reproducible.
    sample = df.head(SAMPLE_SIZE).copy()

    results = []

    total_tp = 0
    total_fp = 0
    total_fn = 0

    for index, row in sample.iterrows():

        resume_text = build_resume_text(row)

        expected = {
            normalize_skill(skill)
            for skill in read_skill_list(row["skills"])
        }

        parsed_result = parse_resume(resume_text)

        predicted = {
            normalize_skill(item["skill"])
            for item in parsed_result["skills"]
        }

        true_positive = len(expected.intersection(predicted))
        false_positive = len(predicted - expected)
        false_negative = len(expected - predicted)

        total_tp += true_positive
        total_fp += false_positive
        total_fn += false_negative

        results.append(
            {
                "row_number": index,
                "expected_count": len(expected),
                "predicted_count": len(predicted),
                "true_positive": true_positive,
                "false_positive": false_positive,
                "false_negative": false_negative,
            }
        )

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

    # For this evaluation we treat each expected skill as
    # a positive item and each incorrect extracted skill as
    # a false positive.
    false_positive_rate = (
        total_fp / (total_fp + total_tp + total_fn)
        if total_fp + total_tp + total_fn > 0
        else 0
    )

    results_df = pd.DataFrame(results)

    results_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\n========== PARSER EVALUATION ==========")

    print("Dataset size:", len(df))
    print("Evaluation sample:", len(sample))

    print("\nTrue positives:", total_tp)
    print("False positives:", total_fp)
    print("False negatives:", total_fn)

    print("\nPrecision:", round(precision * 100, 2), "%")
    print("Recall:", round(recall * 100, 2), "%")
    print(
        "False Positive Rate:",
        round(false_positive_rate * 100, 2),
        "%"
    )

    print("\nResults saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    evaluate()