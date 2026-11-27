from flask import Flask, request, jsonify, send_from_directory
from prediction import (
    predict_student_career,
    skill_gap_analysis,
    learning_recommendations
)
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Frontend folder is beside Backend
FRONTEND_DIR = os.path.join(BASE_DIR, "..", "Frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR)


# Open the home page
@app.route("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


# Open other frontend pages and files
@app.route("/<path:filename>")
def frontend_files(filename):
    return send_from_directory(FRONTEND_DIR, filename)


# Receive student details and predict career
@app.route("/predict", methods=["POST"])
def predict():
    try:
        student_data = request.get_json()

        if not student_data:
            return jsonify({
                "error": "Please provide student details."
            }), 400

        # Predict career
        career = predict_student_career(student_data)

        # Skill gap analysis
        skill_report = skill_gap_analysis(student_data)

        # Learning suggestions
        learning_report = learning_recommendations(skill_report)

        return jsonify({
            "recommended_career": career,
            "skill_gap_analysis": skill_report,
            "learning_recommendations": learning_report
        })

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception as error:
        return jsonify({"error": str(error)}), 500


if __name__ == "__main__":
    app.run(debug=True)