import os
import joblib
import pandas as pd

# Locate the saved model
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "..",
    "Noteboooks",
    "ML_Results",
    "final_career_recommendation_model.pkl"
)

# Load the trained pipeline
model = joblib.load(MODEL_PATH)

# Get the exact input columns from the trained model
preprocessor = model.named_steps["preprocessor"]

NUMERICAL_COLUMNS = list(
    preprocessor.transformers_[0][2]
)

CATEGORICAL_COLUMNS = list(
    preprocessor.transformers_[1][2]
)

REQUIRED_COLUMNS = NUMERICAL_COLUMNS + CATEGORICAL_COLUMNS


def predict_student_career(student_data):
    """Predict a career using the trained ML pipeline."""

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in student_data
    ]

    if missing_columns:
        raise ValueError(
            "Missing student details: " + ", ".join(missing_columns)
        )

    # Keep the exact feature order used during training
    student_df = pd.DataFrame(
        [[student_data[column] for column in REQUIRED_COLUMNS]],
        columns=REQUIRED_COLUMNS
    )

    prediction = model.predict(student_df)

    return str(prediction[0])


def skill_gap_analysis(student_data):
    """Compare three student skill scores with example target scores."""

    required_skills = {
        "Programming_Skill": 80,
        "Analytical_Skill": 75,
        "Communication_Skill": 70
    }

    results = []

    for skill, required_score in required_skills.items():
        current_score = float(student_data[skill])
        gap = max(0, required_score - current_score)

        results.append({
            "Skill": skill,
            "Current Score": current_score,
            "Required Score": required_score,
            "Skill Gap": gap,
            "Status": (
                "Skill Level Achieved"
                if gap == 0
                else "Needs Improvement"
            )
        })

    return results


def learning_recommendations(skill_report):
    """Provide simple learning suggestions for skills needing improvement."""

    suggestions = {
        "Programming_Skill": "Practice Java or Python and build small projects.",
        "Analytical_Skill": "Practice problem-solving, logic and data analysis.",
        "Communication_Skill": "Practice presentations, writing and group discussions."
    }

    recommendations = []

    for item in skill_report:
        if item["Status"] == "Needs Improvement":
            recommendations.append({
                "Skill": item["Skill"],
                "Recommendation": suggestions[item["Skill"]]
            })

    return recommendations