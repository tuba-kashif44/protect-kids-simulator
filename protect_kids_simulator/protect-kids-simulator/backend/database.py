import sqlite3
import hashlib
import json
from datetime import datetime, timedelta

DB_PATH = '../database/protect_kids.db'

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('student','parent','teacher')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER REFERENCES users(id),
            xp INTEGER DEFAULT 0,
            level INTEGER DEFAULT 1,
            streak INTEGER DEFAULT 0,
            last_active DATE,
            avatar TEXT DEFAULT '😊',
            class_id INTEGER
        );

        CREATE TABLE IF NOT EXISTS classes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            teacher_id INTEGER REFERENCES users(id),
            school TEXT,
            grade TEXT
        );

        CREATE TABLE IF NOT EXISTS parent_child (
            parent_id INTEGER REFERENCES users(id),
            child_id  INTEGER REFERENCES students(id),
            PRIMARY KEY (parent_id, child_id)
        );

        CREATE TABLE IF NOT EXISTS scenarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            difficulty TEXT CHECK(difficulty IN ('easy','medium','hard','expert')),
            topic TEXT,
            message TEXT,
            fake_url TEXT,
            correct_answer TEXT,
            explanation TEXT,
            xp_reward INTEGER DEFAULT 50,
            is_ai_generated BOOLEAN DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS missions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            difficulty TEXT,
            scenario_ids TEXT,
            xp_total INTEGER DEFAULT 100,
            unlock_level INTEGER DEFAULT 1,
            emoji TEXT DEFAULT '🎯'
        );

        CREATE TABLE IF NOT EXISTS student_answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER REFERENCES students(id),
            scenario_id INTEGER REFERENCES scenarios(id),
            answer TEXT,
            is_correct BOOLEAN,
            time_taken INTEGER,
            answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS badges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            emoji TEXT,
            description TEXT,
            criteria TEXT
        );

        CREATE TABLE IF NOT EXISTS student_badges (
            student_id INTEGER REFERENCES students(id),
            badge_id INTEGER REFERENCES badges(id),
            earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (student_id, badge_id)
        );

        CREATE TABLE IF NOT EXISTS class_missions (
            class_id INTEGER REFERENCES classes(id),
            mission_id INTEGER REFERENCES missions(id),
            assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            due_date DATE,
            PRIMARY KEY (class_id, mission_id)
        );
    ''')

    # Seed default scenarios
    existing = c.execute('SELECT COUNT(*) FROM scenarios').fetchone()[0]
    if existing == 0:
        _seed_scenarios(c)
        _seed_badges(c)
        _seed_missions(c)

    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")

def _seed_scenarios(c):
    scenarios = [
        ('The Fake Robux Trap', 'Identify a fake Roblox giveaway message', 'easy', 'phishing',
         '🎉 CONGRATULATIONS! You have been selected to receive 10,000 FREE ROBUX! Claim NOW before it expires!',
         'roblox-free-robux-claim.xyz', 'report',
         'This is a phishing scam! Real Roblox never sends unsolicited free Robux offers. The URL is fake.', 50),

        ('Fake Minecraft Login', 'Detect a fake login page designed to steal your password', 'medium', 'fake_login',
         'Your Minecraft account has been suspended. Login immediately to verify your account.',
         'minecraft-verify-login.net/suspended', 'report',
         'This is a phishing page! The URL is not minecraft.net. Never enter your password on suspicious sites.', 100),

        ('The V-Bucks Scammer', 'A player offers free V-Bucks in exchange for your account info', 'medium', 'social_engineering',
         'Hey! I can give you 5000 free V-Bucks! Just send me your Epic Games username and password!',
         None, 'report',
         'Never share your passwords! Real Epic Games employees will NEVER ask for your password.', 100),

        ('Prize Email Scam', 'Identify a fake prize notification email', 'hard', 'phishing',
         'Congratulations! You have won a PlayStation 5! Click the link and enter your details to claim.',
         'ps5-winner-claim.co/getprize', 'report',
         'This is a phishing scam designed to steal your personal information and credit card details.', 200),

        ('Fake Game Moderator', 'A "moderator" asks you to test an exploit', 'hard', 'social_engineering',
         'Hi, I am an official game moderator. We need you to test a new feature. Please share your session token.',
         None, 'report',
         'Real moderators NEVER ask players for session tokens or account information through chat.', 200),
    ]
    c.executemany(
        'INSERT INTO scenarios (title,description,difficulty,topic,message,fake_url,correct_answer,explanation,xp_reward) VALUES (?,?,?,?,?,?,?,?,?)',
        scenarios
    )

def _seed_badges(c):
    badges = [
        ('Phishing Hunter', '🎣', 'Correctly identified 5 phishing scenarios', 'phishing_correct >= 5'),
        ('Link Detective', '🔍', 'Spotted 3 fake URLs', 'fake_url_correct >= 3'),
        ('Social Shield', '🛡️', 'Resisted 3 social engineering attacks', 'social_correct >= 3'),
        ('Speed Demon', '⚡', 'Answered correctly in under 5 seconds', 'fast_answer >= 1'),
        ('Cyber Hero', '🦸', 'Completed 10 missions', 'missions_complete >= 10'),
        ('Fake Login Master', '🔐', 'Identified all fake login pages', 'fake_login_correct >= 3'),
    ]
    c.executemany('INSERT INTO badges (name,emoji,description,criteria) VALUES (?,?,?,?)', badges)

def _seed_missions(c):
    missions = [
        ('The Robux Raid', 'Stop Shadow Hacker from stealing gaming accounts with fake Robux offers!', 'easy', '1', 50, 1, '🎮'),
        ('Login Page Trap', 'Detect fake login pages before players fall for them!', 'medium', '2', 100, 3, '🔐'),
        ('Chat Danger Zone', 'Protect online friends from social engineering attacks!', 'medium', '3', 100, 5, '💬'),
        ('The Big Prize Scam', 'Multiple fake prize notifications — sort real from fake!', 'hard', '4', 200, 7, '🎁'),
        ('Moderator Mayhem', 'Catch the fake moderators before they steal accounts!', 'hard', '5', 200, 9, '👾'),
    ]
    c.executemany('INSERT INTO missions (title,description,difficulty,scenario_ids,xp_total,unlock_level,emoji) VALUES (?,?,?,?,?,?,?)', missions)


# ─── USER FUNCTIONS ─────────────────────────────────────────
def get_user(username, password, role):
    conn = get_db()
    user = conn.execute(
        'SELECT * FROM users WHERE username=? AND password=? AND role=?',
        (username, hash_password(password), role)
    ).fetchone()
    conn.close()
    return dict(user) if user else None

def create_user(username, password, role, name):
    conn = get_db()
    try:
        conn.execute(
            'INSERT INTO users (username, password, role, name) VALUES (?,?,?,?)',
            (username, hash_password(password), role, name)
        )
        if role == 'student':
            user_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
            conn.execute('INSERT INTO students (user_id) VALUES (?)', (user_id,))
        conn.commit()
        return {'success': True, 'message': 'Account created successfully!'}
    except sqlite3.IntegrityError:
        return {'success': False, 'error': 'Username already exists'}
    finally:
        conn.close()


# ─── STUDENT FUNCTIONS ──────────────────────────────────────
def get_student_stats(student_id):
    conn = get_db()
    student = conn.execute(
        '''SELECT s.*, u.name, u.username,
           COUNT(DISTINCT sa.scenario_id) as missions_done,
           ROUND(AVG(CASE WHEN sa.is_correct THEN 100.0 ELSE 0 END),1) as accuracy
           FROM students s JOIN users u ON s.user_id=u.id
           LEFT JOIN student_answers sa ON sa.student_id=s.id
           WHERE s.id=? GROUP BY s.id''',
        (student_id,)
    ).fetchone()
    conn.close()
    return dict(student) if student else {}

def get_missions_for_student(student_id):
    conn = get_db()
    missions = conn.execute('SELECT * FROM missions').fetchall()
    conn.close()
    return [dict(m) for m in missions]

def record_answer(student_id, scenario_id, answer, time_taken):
    conn = get_db()
    scenario = conn.execute('SELECT * FROM scenarios WHERE id=?', (scenario_id,)).fetchone()
    is_correct = scenario['correct_answer'] == answer

    conn.execute(
        'INSERT INTO student_answers (student_id, scenario_id, answer, is_correct, time_taken) VALUES (?,?,?,?,?)',
        (student_id, scenario_id, answer, is_correct, time_taken)
    )

    if is_correct:
        xp_gain = scenario['xp_reward']
        if time_taken < 5:
            xp_gain = int(xp_gain * 1.5)
        conn.execute('UPDATE students SET xp = xp + ? WHERE id = ?', (xp_gain, student_id))
        _check_badges(conn, student_id)
        _update_level(conn, student_id)

    conn.commit()
    conn.close()
    return {
        'is_correct': is_correct,
        'xp_earned': scenario['xp_reward'] if is_correct else 0,
        'correct_answer': scenario['correct_answer']
    }

def _update_level(conn, student_id):
    student = conn.execute('SELECT xp FROM students WHERE id=?', (student_id,)).fetchone()
    xp = student['xp']
    level = max(1, xp // 100)
    conn.execute('UPDATE students SET level=? WHERE id=?', (level, student_id))

def _check_badges(conn, student_id):
    correct_count = conn.execute(
        'SELECT COUNT(*) FROM student_answers WHERE student_id=? AND is_correct=1',
        (student_id,)
    ).fetchone()[0]
    if correct_count >= 5:
        conn.execute(
            'INSERT OR IGNORE INTO student_badges (student_id, badge_id) SELECT ?, id FROM badges WHERE name="Phishing Hunter"',
            (student_id,)
        )

def get_student_badges(student_id):
    conn = get_db()
    badges = conn.execute(
        'SELECT b.* FROM badges b JOIN student_badges sb ON b.id=sb.badge_id WHERE sb.student_id=?',
        (student_id,)
    ).fetchall()
    conn.close()
    return [dict(b) for b in badges]


# ─── LEADERBOARD ────────────────────────────────────────────
def get_leaderboard(period='alltime', class_id=None):
    conn = get_db()
    query = '''
        SELECT u.name, s.xp, s.level, s.streak,
               COUNT(DISTINCT sa.scenario_id) as missions
        FROM students s JOIN users u ON s.user_id=u.id
        LEFT JOIN student_answers sa ON sa.student_id=s.id AND sa.is_correct=1
    '''
    if period == 'week':
        query += " AND sa.answered_at >= datetime('now', '-7 days')"
    if class_id:
        query += f' WHERE s.class_id={class_id}'
    query += ' GROUP BY s.id ORDER BY s.xp DESC LIMIT 20'
    rows = conn.execute(query).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─── PARENT ─────────────────────────────────────────────────
def get_children(parent_id):
    conn = get_db()
    children = conn.execute(
        '''SELECT s.*, u.name FROM students s JOIN users u ON s.user_id=u.id
           JOIN parent_child pc ON pc.child_id=s.id WHERE pc.parent_id=?''',
        (parent_id,)
    ).fetchall()
    conn.close()
    return [dict(c) for c in children]

def generate_child_report(child_id):
    conn = get_db()
    stats = get_student_stats(child_id)
    topic_scores = conn.execute(
        '''SELECT sc.topic,
           ROUND(AVG(CASE WHEN sa.is_correct THEN 100.0 ELSE 0 END),1) as score
           FROM student_answers sa JOIN scenarios sc ON sc.id=sa.scenario_id
           WHERE sa.student_id=? GROUP BY sc.topic''',
        (child_id,)
    ).fetchall()
    conn.close()
    return {
        'stats': stats,
        'topic_scores': [dict(t) for t in topic_scores],
        'risk_level': _calculate_risk(stats)
    }

def _calculate_risk(stats):
    accuracy = stats.get('accuracy') or 0
    if accuracy >= 80: return 'low'
    elif accuracy >= 60: return 'moderate'
    return 'high'


# ─── TEACHER ────────────────────────────────────────────────
def get_class_overview(teacher_id):
    conn = get_db()
    classes = conn.execute('SELECT * FROM classes WHERE teacher_id=?', (teacher_id,)).fetchall()
    result = []
    for cls in classes:
        students = conn.execute(
            '''SELECT s.*, u.name,
               ROUND(AVG(CASE WHEN sa.is_correct THEN 100.0 ELSE 0 END),1) as accuracy
               FROM students s JOIN users u ON s.user_id=u.id
               LEFT JOIN student_answers sa ON sa.student_id=s.id
               WHERE s.class_id=? GROUP BY s.id''',
            (cls['id'],)
        ).fetchall()
        result.append({**dict(cls), 'students': [dict(s) for s in students]})
    conn.close()
    return result

def assign_mission_to_class(class_id, mission_id, due_date=None):
    conn = get_db()
    conn.execute(
        'INSERT OR REPLACE INTO class_missions (class_id, mission_id, due_date) VALUES (?,?,?)',
        (class_id, mission_id, due_date)
    )
    conn.commit()
    conn.close()
    return {'success': True, 'message': 'Mission assigned to class!'}

def get_risk_report(class_id):
    conn = get_db()
    students = conn.execute(
        '''SELECT u.name, s.xp, s.level,
           ROUND(AVG(CASE WHEN sa.is_correct THEN 100.0 ELSE 0 END),1) as accuracy,
           COUNT(sa.id) as total_attempts
           FROM students s JOIN users u ON s.user_id=u.id
           LEFT JOIN student_answers sa ON sa.student_id=s.id
           WHERE s.class_id=? GROUP BY s.id''',
        (class_id,)
    ).fetchall()
    conn.close()
    return [{'name': r['name'], 'accuracy': r['accuracy'], 'risk': _calculate_risk(dict(r))} for r in students]

def get_scenarios(difficulty='easy'):
    conn = get_db()
    scenarios = conn.execute('SELECT * FROM scenarios WHERE difficulty=?', (difficulty,)).fetchall()
    conn.close()
    return [dict(s) for s in scenarios]
