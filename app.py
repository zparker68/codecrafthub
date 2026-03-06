from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import os
import uuid
from datetime import datetime

app = Flask(__name__)
CORS(app)

DATA_FILE = "courses.json"

VALID_STATUSES = ["draft", "published", "archived"]


# ---------- helpers ----------

def load_courses():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_courses(courses):
    with open(DATA_FILE, "w") as f:
        json.dump(courses, f, indent=2)


def find_course(courses, course_id):
    return next((c for c in courses if c["id"] == course_id), None)


def validate_course_body(data, require_all=True):
    errors = []
    required_fields = ["title", "description", "instructor", "status"]

    if require_all:
        for field in required_fields:
            if field not in data or not str(data[field]).strip():
                errors.append(f"'{field}' is required and cannot be empty.")

    if "status" in data and data["status"] not in VALID_STATUSES:
        errors.append(f"'status' must be one of: {', '.join(VALID_STATUSES)}.")

    if "title" in data and len(str(data.get("title", "")).strip()) > 200:
        errors.append("'title' must be 200 characters or fewer.")

    return errors


# ---------- routes ----------

@app.route("/api/courses", methods=["GET"])
def get_courses():
    courses = load_courses()

    # optional ?search= query param
    search = request.args.get("search", "").lower().strip()
    if search:
        courses = [
            c for c in courses
            if search in c["title"].lower() or search in c["description"].lower()
        ]

    return jsonify({
        "success": True,
        "count": len(courses),
        "data": courses
    }), 200


@app.route("/api/courses/<course_id>", methods=["GET"])
def get_course(course_id):
    courses = load_courses()
    course = find_course(courses, course_id)

    if not course:
        return jsonify({"success": False, "error": "Course not found."}), 404

    return jsonify({"success": True, "data": course}), 200


@app.route("/api/courses", methods=["POST"])
def create_course():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"success": False, "error": "Request body must be valid JSON."}), 400

    errors = validate_course_body(data, require_all=True)
    if errors:
        return jsonify({"success": False, "errors": errors}), 400

    courses = load_courses()

    new_course = {
        "id": str(uuid.uuid4()),
        "title": data["title"].strip(),
        "description": data["description"].strip(),
        "instructor": data["instructor"].strip(),
        "status": data["status"],
        "createdAt": datetime.utcnow().isoformat() + "Z",
        "updatedAt": datetime.utcnow().isoformat() + "Z"
    }

    courses.append(new_course)
    save_courses(courses)

    return jsonify({"success": True, "data": new_course}), 201


@app.route("/api/courses/<course_id>", methods=["PUT"])
def update_course(course_id):
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"success": False, "error": "Request body must be valid JSON."}), 400

    courses = load_courses()
    course = find_course(courses, course_id)

    if not course:
        return jsonify({"success": False, "error": "Course not found."}), 404

    errors = validate_course_body(data, require_all=False)
    if errors:
        return jsonify({"success": False, "errors": errors}), 400

    updatable = ["title", "description", "instructor", "status"]
    for field in updatable:
        if field in data:
            course[field] = data[field].strip() if isinstance(data[field], str) else data[field]

    course["updatedAt"] = datetime.utcnow().isoformat() + "Z"
    save_courses(courses)

    return jsonify({"success": True, "data": course}), 200


@app.route("/api/courses/<course_id>", methods=["DELETE"])
def delete_course(course_id):
    courses = load_courses()
    course = find_course(courses, course_id)

    if not course:
        return jsonify({"success": False, "error": "Course not found."}), 404

    courses = [c for c in courses if c["id"] != course_id]
    save_courses(courses)

    return jsonify({
        "success": True,
        "message": f"Course '{course['title']}' deleted successfully."
    }), 200


@app.route("/api/stats", methods=["GET"])
def get_stats():
    courses = load_courses()
    stats = {
        "total": len(courses),
        "by_status": {}
    }
    for status in VALID_STATUSES:
        stats["by_status"][status] = sum(1 for c in courses if c["status"] == status)

    return jsonify({"success": True, "data": stats}), 200


# ---------- error handlers ----------

@app.errorhandler(404)
def not_found(e):
    return jsonify({"success": False, "error": "Route not found."}), 404


@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({"success": False, "error": "Method not allowed."}), 405


if __name__ == "__main__":
    app.run(debug=True, port=5000)
