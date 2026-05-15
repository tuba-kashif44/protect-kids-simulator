from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import json
import os
from database import init_db, get_db, get_or_create_player

app = Flask(__name__)
CORS(app)

# Paths
BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
FRONTEND    = os.path.join(BASE_DIR, '..', 'frontend')
SIMULATIONS = os.path.join(BASE_DIR, '..', 'simulations')

# Initialise DB on startup
init_db()

# ─────────────────────────────────────────────
# 1. Serve frontend pages
# ─────────────────────────────────────────────

@app.route('/')
def home():
    return send_from_directory(FRONTEND, 'index.html')

@app.route('/fake-ads')
def fake_ads_page():
    return send_from_directory(FRONTEND, 'fake_ads.html')

@app.route('/leaderboard-page')
def leaderboard_page():
    return send_from_directory(FRONTEND, 'leaderboard.html')

# ─────────────────────────────────────────────
# 2. Scenario data endpoints
# ─────────────────────────────────────────────

@app.route('/api/scenarios/<difficulty>')
def get_scenarios(difficulty):
    """Return ad scenarios for a given difficulty: easy | medium | hard"""
    valid = ['easy', 'medium', 'hard']
    if difficulty not in valid:
        return jsonify({'error': 'Invalid difficulty. Choose: easy, medium, hard'}), 400
    
    filepath = os.path.join(SIMULATIONS, f'fake_ads_{difficulty}.json')
    if not os.path.exists(filepath):
        return jsonify({'error': f'Scenario file not found: fake_ads_{difficulty}.json'}), 404
    
    with open(filepath, 'r', encoding='utf-8') as f:
        scenarios = json.load(f)
    
    return jsonify({'difficulty': difficulty, 'count': len(scenarios), 'scenarios': scenarios})

@app.route('/api/scenarios/all')
def get_all_scenarios():
    """Return all scenarios merged (easy + medium + hard) for mixed mode"""
    all_scenarios = []
    for diff in ['easy', 'medium', 'hard']:
        fp = os.path.join(SIMULATIONS, f'fake_ads_{diff}.json')
        if os.path.exists(fp):
            with open(fp, 'r', encoding='utf-8') as f:
                data = json.load(f)
                all_scenarios.extend(data)
    return jsonify({'count': len(all_scenarios), 'scenarios': all_scenarios})

# ─────────────────────────────────────────────
# 3. Save score endpoint
# ─────────────────────────────────────────────

@app.route('/api/scores', methods=['POST'])
def save_score():
    """
    POST body (JSON):
    {
        "username": "CyberKid42",
        "difficulty": "medium",
        "score": 850,
        "xp_earned": 1040,
        "correct_answers": 5,
        "total_questions": 6,
        "max_streak": 3,
        "time_taken_seconds": 142,
        "answers": [
            {"question_id": "m1", "was_correct": true, "time_to_answer": 8.4},
            ...
        ]
    }
    """
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON body provided'}), 400

    required = ['username', 'difficulty', 'score', 'xp_earned']
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({'error': f'Missing fields: {missing}'}), 400

    username   = str(data['username']).strip()[:30]
    difficulty = data['difficulty']
    if difficulty not in ['easy', 'medium', 'hard']:
        return jsonify({'error': 'difficulty must be easy / medium / hard'}), 400

    try:
        player_id = get_or_create_player(username)
        conn = get_db()
        cursor = conn.cursor()

        # Insert session score
        cursor.execute('''
            INSERT INTO scores
            (player_id, difficulty, score, xp_earned, correct_answers,
             total_questions, max_streak, time_taken_seconds)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            player_id,
            difficulty,
            int(data.get('score', 0)),
            int(data.get('xp_earned', 0)),
            int(data.get('correct_answers', 0)),
            int(data.get('total_questions', 0)),
            int(data.get('max_streak', 0)),
            int(data.get('time_taken_seconds', 0))
        ))
        score_id = cursor.lastrowid

        # Insert per-question answer log
        for ans in data.get('answers', []):
            cursor.execute('''
                INSERT INTO answer_log
                (player_id, question_id, difficulty, was_correct, time_to_answer_seconds)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                player_id,
                ans.get('question_id', ''),
                difficulty,
                1 if ans.get('was_correct') else 0,
                float(ans.get('time_to_answer', 0))
            ))

        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'message': f'Score saved for {username}!',
            'score_id': score_id,
            'player_id': player_id
        }), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ─────────────────────────────────────────────
# 4. Leaderboard endpoints
# ─────────────────────────────────────────────

@app.route('/api/leaderboard')
def leaderboard():
    """
    Query params:
      difficulty = easy | medium | hard | all (default: all)
      limit      = 1-50 (default: 10)
    Returns top scores grouped by player (best score per player).
    """
    difficulty = request.args.get('difficulty', 'all')
    limit      = min(int(request.args.get('limit', 10)), 50)

    conn = get_db()
    cursor = conn.cursor()

    if difficulty == 'all':
        cursor.execute('''
            SELECT p.username,
                   SUM(s.xp_earned)       AS total_xp,
                   MAX(s.score)            AS best_score,
                   COUNT(s.id)             AS games_played,
                   SUM(s.correct_answers)  AS total_correct,
                   SUM(s.total_questions)  AS total_questions,
                   MAX(s.max_streak)       AS best_streak
            FROM scores s
            JOIN players p ON p.id = s.player_id
            GROUP BY s.player_id
            ORDER BY total_xp DESC
            LIMIT ?
        ''', (limit,))
    else:
        cursor.execute('''
            SELECT p.username,
                   MAX(s.score)            AS best_score,
                   MAX(s.xp_earned)        AS best_xp,
                   COUNT(s.id)             AS games_played,
                   MAX(s.max_streak)       AS best_streak,
                   MAX(s.correct_answers)  AS best_correct,
                   s.difficulty
            FROM scores s
            JOIN players p ON p.id = s.player_id
            WHERE s.difficulty = ?
            GROUP BY s.player_id
            ORDER BY best_score DESC
            LIMIT ?
        ''', (difficulty, limit))

    rows = cursor.fetchall()
    conn.close()

    board = []
    for rank, row in enumerate(rows, start=1):
        entry = dict(row)
        entry['rank'] = rank
        # Calculate accuracy %
        tq = entry.get('total_questions', 0) or entry.get('best_correct', 0)
        tc = entry.get('total_correct', 0)
        entry['accuracy'] = round((tc / tq * 100), 1) if tq else 0
        board.append(entry)

    return jsonify({'difficulty': difficulty, 'leaderboard': board})

@app.route('/api/leaderboard/player/<username>')
def player_stats(username):
    """Get all scores for a specific player"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT s.*, p.username
        FROM scores s
        JOIN players p ON p.id = s.player_id
        WHERE p.username = ?
        ORDER BY s.completed_at DESC
        LIMIT 20
    ''', (username,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()

    if not rows:
        return jsonify({'error': 'Player not found'}), 404
    return jsonify({'username': username, 'history': rows})

# ─────────────────────────────────────────────
# 5. Stats endpoint (for admin / dashboard)
# ─────────────────────────────────────────────

@app.route('/api/stats')
def global_stats():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT COUNT(*) as c FROM players')
    total_players = cursor.fetchone()['c']

    cursor.execute('SELECT COUNT(*) as c FROM scores')
    total_games = cursor.fetchone()['c']

    cursor.execute('SELECT question_id, COUNT(*) as attempts, SUM(was_correct) as correct FROM answer_log GROUP BY question_id ORDER BY attempts DESC')
    question_stats = [dict(r) for r in cursor.fetchall()]
    for q in question_stats:
        q['fail_rate'] = round((1 - q['correct'] / q['attempts']) * 100, 1) if q['attempts'] else 0

    conn.close()
    return jsonify({
        'total_players': total_players,
        'total_games': total_games,
        'question_stats': question_stats
    })

# ─────────────────────────────────────────────
# Run
# ─────────────────────────────────────────────

if __name__ == '__main__':
    print("🛡️  Protect Kids Simulator backend running on http://localhost:5000")
    app.run(debug=True, port=5000)
