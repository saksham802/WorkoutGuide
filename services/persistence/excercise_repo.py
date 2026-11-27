
import sqlite3
import streamlit as st
from pathlib import Path

_DB_PATH = str(
    Path(__file__).parent.parent.parent / "data.db"
)


@st.cache_resource
def _getConnection():
    conn = sqlite3.connect(
        _DB_PATH,
        check_same_thread=False
    )

    conn.row_factory = sqlite3.Row

    # Enable foreign key constraints
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db():
    conn = _getConnection()

    with conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS exercises (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES user(id),
                exercise_name TEXT NOT NULL,
                reps INTEGER NOT NULL DEFAULT 0,
                sets INTEGER NOT NULL DEFAULT 0,
                time INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def getUser(username):
    conn = _getConnection()

    return conn.execute("""
        SELECT * FROM user
        WHERE username = ?
    """, (username,)).fetchone()


def create_user(username):
    conn = _getConnection()

    with conn:
        conn.execute("""
            INSERT INTO user (username)
            VALUES (?)
        """, (username,))

    return getUser(username)


def getOrCreateUser(username):
    user = getUser(username)

    if user is None:
        user = create_user(username)

    return user


def add_exercise(user_id, exercise_name, reps, sets, time):
    conn = _getConnection()

    with conn:
        exist = conn.execute("""
            SELECT * FROM exercises
            WHERE user_id = ?
            AND exercise_name = ?
            AND DATE(created_at) = DATE('now')
        """, (user_id, exercise_name)).fetchone()

        if exist:
            conn.execute("""
                UPDATE exercises
                SET reps = reps + ?,
                    sets = sets + ?,
                    time = time + ?
                WHERE id = ?
            """, (int(reps), int(sets), int(time), exist['id']))

        else:
            conn.execute("""
                INSERT INTO exercises
                (user_id, exercise_name, sets, reps, time)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, exercise_name, int(sets), int(reps), int(time)))


def getExercise(userid):
    conn = _getConnection()

    return conn.execute("""
        SELECT * FROM exercises
        WHERE user_id = ?
        ORDER BY created_at DESC, id DESC
    """, (userid,)).fetchall()


def getUserStats(userid):
    conn = _getConnection()
    row = conn.execute("""
        SELECT 
            COUNT(*) as session_count,
            COALESCE(SUM(reps), 0) as total_reps,
            COALESCE(SUM(sets), 0) as total_sets,
            COALESCE(SUM(time), 0) as total_time
        FROM exercises
        WHERE user_id = ?
    """, (userid,)).fetchone()
    if row:
        return {
            "session_count": row["session_count"],
            "total_reps": row["total_reps"],
            "total_sets": row["total_sets"],
            "total_time": row["total_time"],
        }
    return {"session_count": 0, "total_reps": 0, "total_sets": 0, "total_time": 0}


def getExerciseSummary(userid):
    conn = _getConnection()
    rows = conn.execute("""
        SELECT 
            exercise_name,
            SUM(reps) as total_reps,
            SUM(sets) as total_sets,
            SUM(time) as total_time
        FROM exercises
        WHERE user_id = ?
        GROUP BY exercise_name
        ORDER BY total_reps DESC
    """, (userid,)).fetchall()
    return [dict(row) for row in rows]


def clearUserHistory(userid):
    conn = _getConnection()
    with conn:
        conn.execute("DELETE FROM exercises WHERE user_id = ?", (userid,))
