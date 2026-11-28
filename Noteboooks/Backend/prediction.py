
import joblib
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

MODEL_PATH = (
    PROJECT_DIR
    / "ML_Results"
    / "final_career_recommendation_model.pkl"
)

# ==========================================
# 2. LOAD EXISTING TRAINED MODEL
# ==========================================

model = None
MODEL_MESSAGE = ""

try:
    model = joblib.load(MODEL_PATH)
    MODEL_MESSAGE = "Trained Random Forest model loaded successfully."

except Exception as error:
    MODEL_MESSAGE = f"Model loading failed: {error}"


# ==========================================
# 3. GET MODEL INPUT FEATURES
# ==========================================

MODEL_FEATURES = []
NUMERICAL_FEATURES = []

if model is not None:
    MODEL_FEATURES = list(model.feature_names_in_)

    preprocessor = model.named_steps["preprocessor"]

    for name, transformer, columns in preprocessor.transformers_:
        if name == "num":
            NUMERICAL_FEATURES = list(columns)


# ==========================================
# 4. MODEL STATUS
# ==========================================

def model_status():

    return {
        "loaded": model is not None,
        "message": MODEL_MESSAGE,
        "model_path": str(MODEL_PATH),
        "features": MODEL_FEATURES
    }


# ==========================================
# 5. CAREER PREDICTION
# ==========================================

def predict_student_career(student_data):

    if model is None:
        raise RuntimeError(MODEL_MESSAGE)

    if not isinstance(student_data, dict):
        raise ValueError("Student data must be a dictionary.")

    missing_features = [
        feature
        for feature in MODEL_FEATURES
        if feature not in student_data
        or student_data[feature] in (None, "")
    ]

    if missing_features:
        raise ValueError(
            "Missing student details: "
            + ", ".join(missing_features)
        )

    # Keep the exact feature order used during training
    student_df = pd.DataFrame(
        [[student_data[feature] for feature in MODEL_FEATURES]],
        columns=MODEL_FEATURES
    )

    # Convert numerical inputs into numbers
    for feature in NUMERICAL_FEATURES:
        student_df[feature] = pd.to_numeric(
            student_df[feature],
            errors="coerce"
        )

    prediction = model.predict(student_df)

    return str(prediction[0])


# ==========================================
# 6. SKILL GAP ANALYSIS
# ==========================================

def skill_gap_analysis(student_data):

    required_skills = {
        "Programming_Skill": 80,
        "Analytical_Skill": 75,
        "Communication_Skill": 70
    }

    results = []

    for skill, required_score in required_skills.items():

        if skill not in student_data:
            raise ValueError(
                f"Missing skill information: {skill}"
            )

        try:
            current_score = float(student_data[skill])
        except (ValueError, TypeError):
            raise ValueError(
                f"{skill} must contain a valid number."
            )

        if not 0 <= current_score <= 100:
            raise ValueError(
                f"{skill} must be between 0 and 100."
            )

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


# ==========================================
# 7. LEARNING RECOMMENDATIONS
# ==========================================

def learning_recommendations(skill_report):

    suggestions = {
        "Programming_Skill":
            "Practice Java or Python and build small projects.",

        "Analytical_Skill":
            "Practice problem-solving, logic and data analysis.",

        "Communication_Skill":
            "Practice presentations, writing and group discussions."
    }

    recommendations = []

    for item in skill_report:

        if item["Status"] == "Needs Improvement":

            recommendations.append({
                "Skill": item["Skill"],
                "Recommendation": suggestions[item["Skill"]]
            })

    return recommendations
