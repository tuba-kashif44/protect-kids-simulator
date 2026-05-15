from flask import Flask, request, jsonify, session
from flask_cors import CORS
import database
import ai_engine
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'protect-kids-secret-2026')
CORS(app)

# ─── AUTH ───────────────────────────────────────────────────
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    role = data.get('role', 'student')

    user = database.get_user(username, password, role)
    if user:
        session['user_id'] = user['id']
        session['role'] = role
        return jsonify({'success': True, 'user': user, 'role': role})
    return jsonify({'success': False, 'error': 'Invalid credentials'}), 401


@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    result = database.create_user(
        username=data['username'],
        password=data['password'],
        role=data.get('role', 'student'),
        name=data.get('name', data['username'])
    )
    return jsonify(result)


# ─── STUDENT ROUTES ─────────────────────────────────────────
@app.route('/api/student/<int:student_id>/stats', methods=['GET'])
def get_student_stats(student_id):
    stats = database.get_student_stats(student_id)
    return jsonify(stats)


@app.route('/api/student/<int:student_id>/missions', methods=['GET'])
def get_missions(student_id):
    missions = database.get_missions_for_student(student_id)
    return jsonify(missions)


@app.route('/api/submit-answer', methods=['POST'])
def submit_answer():
    data = request.json
    student_id = data['student_id']
    scenario_id = data['scenario_id']
    answer = data['answer']
    time_taken = data.get('time_taken', 0)

    result = database.record_answer(student_id, scenario_id, answer, time_taken)

    # Get AI explanation via Ollama/LangChain
    explanation = ai_engine.get_explanation(
        scenario_id=scenario_id,
        is_correct=result['is_correct'],
        answer=answer
    )
    result['explanation'] = explanation
    return jsonify(result)


# ─── SCENARIO ROUTES ────────────────────────────────────────
@app.route('/api/scenarios', methods=['GET'])
def get_scenarios():
    difficulty = request.args.get('difficulty', 'easy')
    scenarios = database.get_scenarios(difficulty)
    return jsonify(scenarios)


@app.route('/api/scenarios/generate', methods=['POST'])
def generate_scenario():
    """AI-generated scenario using LangChain"""
    data = request.json
    difficulty = data.get('difficulty', 'easy')
    topic = data.get('topic', 'phishing')
    scenario = ai_engine.generate_scenario(difficulty, topic)
    return jsonify(scenario)


# ─── LEADERBOARD ────────────────────────────────────────────
@app.route('/api/leaderboard', methods=['GET'])
def leaderboard():
    period = request.args.get('period', 'alltime')  # alltime | week | class
    class_id = request.args.get('class_id')
    data = database.get_leaderboard(period, class_id)
    return jsonify(data)


# ─── PARENT ROUTES ──────────────────────────────────────────
@app.route('/api/parent/<int:parent_id>/children', methods=['GET'])
def get_children(parent_id):
    children = database.get_children(parent_id)
    return jsonify(children)


@app.route('/api/parent/child/<int:child_id>/report', methods=['GET'])
def child_report(child_id):
    report = database.generate_child_report(child_id)
    return jsonify(report)


# ─── TEACHER ROUTES ─────────────────────────────────────────
@app.route('/api/teacher/<int:teacher_id>/class', methods=['GET'])
def get_class(teacher_id):
    class_data = database.get_class_overview(teacher_id)
    return jsonify(class_data)


@app.route('/api/teacher/assign-mission', methods=['POST'])
def assign_mission():
    data = request.json
    result = database.assign_mission_to_class(
        class_id=data['class_id'],
        mission_id=data['mission_id'],
        due_date=data.get('due_date')
    )
    return jsonify(result)


@app.route('/api/teacher/risk-report/<int:class_id>', methods=['GET'])
def risk_report(class_id):
    report = database.get_risk_report(class_id)
    return jsonify(report)


# ─── BADGES ─────────────────────────────────────────────────
@app.route('/api/student/<int:student_id>/badges', methods=['GET'])
def get_badges(student_id):
    badges = database.get_student_badges(student_id)
    return jsonify(badges)


if __name__ == '__main__':
    database.init_db()
    print("🛡️  Protect Kids Simulator Backend Running on http://localhost:5000")
    app.run(debug=True, port=5000)
