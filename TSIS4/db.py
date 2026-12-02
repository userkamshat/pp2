import psycopg2
from psycopg2.extras import RealDictCursor
from config import DB_CONFIG


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def initialize_database():
    """Create the two required tables automatically."""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS players (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL
                );
                CREATE TABLE IF NOT EXISTS game_sessions (
                    id SERIAL PRIMARY KEY,
                    player_id INTEGER NOT NULL REFERENCES players(id),
                    score INTEGER NOT NULL,
                    level_reached INTEGER NOT NULL,
                    played_at TIMESTAMP NOT NULL DEFAULT NOW()
                );
                CREATE INDEX IF NOT EXISTS game_sessions_score_idx
                ON game_sessions(score DESC);
            """)
        connection.commit()
    finally:
        connection.close()


def get_or_create_player(username):
    username = username.strip()[:50]
    if not username:
        raise ValueError("Username cannot be empty.")
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO players(username) VALUES (%s) "
                "ON CONFLICT (username) DO NOTHING",
                (username,)
            )
            cursor.execute("SELECT id FROM players WHERE username = %s", (username,))
            player_id = cursor.fetchone()[0]
        connection.commit()
        return player_id
    finally:
        connection.close()


def save_result(username, score, level):
    player_id = get_or_create_player(username)
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """INSERT INTO game_sessions(player_id, score, level_reached)
                   VALUES (%s, %s, %s)""",
                (player_id, score, level)
            )
        connection.commit()
    finally:
        connection.close()


def get_personal_best(username):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """SELECT COALESCE(MAX(gs.score), 0)
                   FROM game_sessions gs
                   JOIN players p ON p.id = gs.player_id
                   WHERE p.username = %s""",
                (username,)
            )
            return cursor.fetchone()[0]
    finally:
        connection.close()


def get_leaderboard(limit=10):
    connection = get_connection()
    try:
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(
                """SELECT p.username, gs.score, gs.level_reached, gs.played_at
                   FROM game_sessions gs
                   JOIN players p ON p.id = gs.player_id
                   ORDER BY gs.score DESC, gs.played_at ASC
                   LIMIT %s""",
                (limit,)
            )
            return cursor.fetchall()
    finally:
        connection.close()
