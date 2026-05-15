import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'protect_kids.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # Players table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Scores table — one row per completed session
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL,
            difficulty TEXT NOT NULL,          -- easy / medium / hard
            score INTEGER NOT NULL DEFAULT 0,
            xp_earned INTEGER NOT NULL DEFAULT 0,
            correct_answers INTEGER DEFAULT 0,
            total_questions INTEGER DEFAULT 0,
            max_streak INTEGER DEFAULT 0,
            time_taken_seconds INTEGER DEFAULT 0,
            completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (player_id) REFERENCES players(id)
        )
    ''')

    # Per-question answers log — for analytics
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS answer_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL,
            question_id TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            was_correct INTEGER NOT NULL,      -- 1 = correct, 0 = wrong
            time_to_answer_seconds REAL,
            answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (player_id) REFERENCES players(id)
        )
    ''')

    conn.commit()
    conn.close()
    print("[DB] Database initialised at:", DB_PATH)

def get_or_create_player(username):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT id FROM players WHERE username = ?', (username,))
    row = cursor.fetchone()
    if row:
        conn.close()
        return row['id']
    cursor.execute('INSERT INTO players (username) VALUES (?)', (username,))
    conn.commit()
    player_id = cursor.lastrowid
    conn.close()
    return player_id
