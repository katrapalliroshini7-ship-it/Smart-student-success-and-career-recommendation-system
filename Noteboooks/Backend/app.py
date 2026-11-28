
"""CareerPath - Flask Backend"""

from pathlib import Path
from datetime import datetime, timezone
import json
import sqlite3
import uuid

from flask import (
    Flask,
    jsonify,
    request,
    send_from_directory
)

from prediction import (
    MODEL_FEATURES,
    model_status,
    predict_student_career,
    skill_gap_analysis,
    learning_recommendations
)

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

FRONTEND_DIR = PROJECT_DIR / "Frontend"
DB_PATH = BASE_DIR / "careerpath.db"

app = Flask(__name__)
app.json.ensure_ascii = False


# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

def db():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    return conn


# ==========================================
# 3. CREATE DATABASE TABLE
# ==========================================

def init_db():

    with db() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS student_reports (

                id TEXT PRIMARY KEY,

                student_id TEXT NOT NULL,

                student_json TEXT NOT NULL,

                model_features_json TEXT NOT NULL,

                predicted_career TEXT NOT NULL,

                skill_gap_json TEXT NOT NULL,

                learning_json TEXT NOT NULL,

                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_student_id
            ON student_reports(student_id)
        """)


# ==========================================
# 4. ERROR RESPONSE
# ==========================================

def fail(message, status=400):

    return jsonify({
        "success": False,
        "error": message
    }), status


# ==========================================
# 5. HOME PAGE
# ==========================================

@app.get("/")
def home():

    return send_from_directory(
        FRONTEND_DIR,
        "index.html"
    )


# ==========================================
# 6. FRONTEND STATIC FILES
# ==========================================

@app.get("/<path:filename>")
def frontend_files(filename):

    return send_from_directory(
        FRONTEND_DIR,
        filename
    )


# ==========================================
# 7. HEALTH CHECK
# ==========================================

@app.get("/api/health")
def health():

    status = model_status()

    return jsonify({

        "success": True,

        "service": "CareerPath",

        "model_loaded": status["loaded"],

        "model_message": status["message"],

        "database": str(DB_PATH)

    })


# ==========================================
# 8. MODEL FEATURES
# ==========================================

@app.get("/api/model/features")
def features():

    return jsonify({

        "success": True,

        "features": MODEL_FEATURES

    })


# ==========================================
# 9. CAREER PREDICTION
# ==========================================

@app.post("/api/predict")
@app.post("/predict")
def predict():

    body = request.get_json(silent=True)

    if not isinstance(body, dict):
        return fail("Request body must be valid JSON.")

    student = body.get("student")

    features = body.get(
        "model_features",
        body.get("features")
    )

    if not isinstance(student, dict):
        return fail("Student details are required.")

    if not isinstance(features, dict):
        return fail("Model features are required.")

    for field in ("name", "studentId"):

        if not str(student.get(field, "")).strip():

            return fail(
                f"Student {field} is required."
            )

    try:

        missing = [
            name for name in MODEL_FEATURES
            if name not in features
            or features[name] is None
            or features[name] == ""
        ]

        if missing:

            return fail(
                "Complete these assessment fields: "
                + ", ".join(missing),
                422
            )

        career = predict_student_career(features)

        skill_report = skill_gap_analysis(features)

        learning = learning_recommendations(
            skill_report
        )

        record_id = str(uuid.uuid4())

        created_at = datetime.now(
            timezone.utc
        ).isoformat()

        with db() as conn:

            conn.execute("""
                INSERT INTO student_reports
                (
                    id,
                    student_id,
                    student_json,
                    model_features_json,
                    predicted_career,
                    skill_gap_json,
                    learning_json,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (

                record_id,

                str(student["studentId"]).strip(),

                json.dumps(student),

                json.dumps(features),

                career,

                json.dumps(skill_report),

                json.dumps(learning),

                created_at

            ))

        return jsonify({

            "success": True,

            "record_id": record_id,

            "student": student,

            "recommended_career": career,

            "skill_gap_analysis": skill_report,

            "learning_recommendations": learning,

            "created_at": created_at

        }), 201

    except ValueError as exc:

        return fail(str(exc), 422)

    except RuntimeError as exc:

        return fail(str(exc), 503)

    except Exception:

        app.logger.exception(
            "Prediction request failed"
        )

        return fail(
            "Unexpected server error while creating the prediction.",
            500
        )


# ==========================================
# 10. STUDENT REPORT LIST
# ==========================================

@app.get("/api/students")
def students():

    with db() as conn:

        rows = conn.execute("""
            SELECT
                id,
                student_id,
                student_json,
                predicted_career,
                created_at

            FROM student_reports

            ORDER BY created_at DESC
        """).fetchall()

    results = []

    for row in rows:

        item = dict(row)

        item["student"] = json.loads(
            item.pop("student_json")
        )

        results.append(item)

    return jsonify({

        "success": True,

        "students": results

    })


# ==========================================
# 11. INDIVIDUAL STUDENT REPORT
# ==========================================

@app.get("/api/students/<record_id>")
def student_report(record_id):

    with db() as conn:

        row = conn.execute(
            "SELECT * FROM student_reports WHERE id = ?",
            (record_id,)
        ).fetchone()

    if row is None:

        return fail("Report not found.", 404)

    item = dict(row)

    field_mapping = {

        "student_json": "student",

        "model_features_json": "model_features",

        "skill_gap_json": "skill_gap_analysis",

        "learning_json": "learning_recommendations"

    }

    for old_key, new_key in field_mapping.items():

        item[new_key] = json.loads(
            item.pop(old_key)
        )

    return jsonify({

        "success": True,

        "report": item

    })


# ==========================================
# 12. LATEST REPORT BY STUDENT ID
# ==========================================

@app.get("/api/students/by-student-id/<student_id>")
def latest_student_report(student_id):

    with db() as conn:

        row = conn.execute("""
            SELECT id

            FROM student_reports

            WHERE student_id = ?

            ORDER BY created_at DESC

            LIMIT 1
        """, (student_id,)).fetchone()

    if row is None:

        return fail(
            "No report exists for this student ID.",
            404
        )

    return student_report(row["id"])


# ==========================================
# 13. NOT FOUND HANDLER
# ==========================================

@app.errorhandler(404)
def not_found(error):

    return fail(
        "Page or API endpoint not found.",
        404
    )


# ==========================================
# 14. START APPLICATION
# ==========================================

init_db()


if __name__ == "__main__":

    print("===================================")

    print("CareerPath server starting...")

    print("Model status:", model_status())

    print("Frontend:", FRONTEND_DIR)

    print("Database:", DB_PATH)

    print("Open http://127.0.0.1:5000")

    print("===================================")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
