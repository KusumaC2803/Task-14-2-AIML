import ast
import pandas as pd

from parser import parse_resume


DATA_FILE = "data/resume_data_for_ranking.csv"


def read_skills(value):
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


def build_text(row):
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


df = pd.read_csv(DATA_FILE)

sample = df.head(10)

for index, row in sample.iterrows():

    expected = read_skills(row["skills"])

    text = build_text(row)

    parsed = parse_resume(text)

    predicted = [
        item["name"]
        for item in parsed["skills"]
    ]

    print("\n" + "=" * 60)
    print("ROW:", index)

    print("\nExpected skills:")
    print(expected)

    print("\nParser input:")
    print(text[:500])

    print("\nPredicted skills:")
    print(predicted)