import ast
import pandas as pd

from parser import parse_resume


DATA_FILE = "data/resume_data_for_ranking.csv"
ONTOLOGY_FILE = "data/skills_ontology.csv"

OUTPUT_FILE = "outputs/evaluation_v2_results.csv"

SAMPLE_SIZE = 100


def read_skill_list(value):
    """Convert a list stored as text into a Python list."""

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


def normalize_skill(skill):
    """Use the same basic normalization for evaluation."""

    return (
        str(skill)
        .strip()
        .lower()
        .replace("-", " ")
        .replace("_", " ")
    )


def build_resume_text(row):
    """Create the actual text given to the parser."""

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


def skill_appears_in_text(skill, text):
    """
    Check whether a labelled skill actually appears
    in the text being evaluated.
    """

    skill = normalize_skill(skill)
    text = normalize_skill(text)

    return skill in text


def evaluate():

    df = pd.read_csv(DATA_FILE)

    ontology = pd.read_csv(ONTOLOGY_FILE)

    ontology_skills = {
        normalize_skill(skill)
        for skill in ontology["skill"].dropna()
    }

    sample = df.head(SAMPLE_SIZE).copy()

    total_tp = 0
    total_fp = 0
    total_fn = 0
    total_tn = 0

    results = []

    for index, row in sample.iterrows():

        text = build_resume_text(row)

        labelled_skills = read_skill_list(
            row["skills"]
        )

        # Only use labelled skills that actually occur
        # in the text supplied to the parser.
        expected = {
            normalize_skill(skill)
            for skill in labelled_skills
            if skill_appears_in_text(skill, text)
        }

        # Keep expected skills that exist in our ontology.
        expected = expected.intersection(
            ontology_skills
        )

        parsed = parse_resume(text)

        predicted = {
            normalize_skill(item["skill"])
            for item in parsed["skills"]
        }

        true_positive = len(
            expected.intersection(predicted)
        )

        false_positive = len(
            predicted - expected
        )

        false_negative = len(
            expected - predicted
        )

        # Finite skill universe = our ontology.
        true_negative = max(
            len(ontology_skills)
            - true_positive
            - false_positive
            - false_negative,
            0
        )

        total_tp += true_positive
        total_fp += false_positive
        total_fn += false_negative
        total_tn += true_negative

        results.append({
            "row_number": index,
            "expected_skills": len(expected),
            "predicted_skills": len(predicted),
            "true_positive": true_positive,
            "false_positive": false_positive,
            "false_negative": false_negative,
            "true_negative": true_negative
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

    false_positive_rate = (
        total_fp / (total_fp + total_tn)
        if total_fp + total_tn > 0
        else 0
    )

    results_df = pd.DataFrame(results)

    results_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\n========== IMPROVED PARSER EVALUATION ==========")

    print("Full dataset:", len(df))
    print("Evaluation sample:", len(sample))
    print("Ontology vocabulary:", len(ontology_skills))

    print("\nTrue positives:", total_tp)
    print("False positives:", total_fp)
    print("False negatives:", total_fn)
    print("True negatives:", total_tn)

    print("\nPrecision:",
          round(precision * 100, 2), "%")

    print("Recall:",
          round(recall * 100, 2), "%")

    print("False Positive Rate:",
          round(false_positive_rate * 100, 2), "%")

    print("\nResults saved to:",
          OUTPUT_FILE)


if __name__ == "__main__":
    evaluate()