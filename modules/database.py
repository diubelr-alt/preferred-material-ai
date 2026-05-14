import sqlite3
import os

DB_NAME = "projects.db"

def get_connection():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    db_path = os.path.join(base_dir, DB_NAME)
    return sqlite3.connect(db_path, check_same_thread=False)

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL,
            length_ft REAL NOT NULL,
            width_ft REAL NOT NULL,
            depth_in REAL NOT NULL,
            area_sqft REAL NOT NULL,
            volume_cuft REAL NOT NULL,
            tons REAL NOT NULL,
            deleted INTEGER NOT NULL DEFAULT 0
        );
    """)
    conn.commit()
    conn.close()

def save_project(data: dict):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO projects (
            project_name, length_ft, width_ft, depth_in,
            area_sqft, volume_cuft, tons, deleted
        ) VALUES (?, ?, ?, ?, ?, ?, ?, 0)
    """, (
        data["project_name"], data["length_ft"], data["width_ft"],
        data["depth_in"], data["area_sqft"], data["volume_cuft"],
        data["tons"]
    ))
    conn.commit()
    conn.close()

def get_projects(active_only=True, deleted_only=False):
    conn = get_connection()
    cur = conn.cursor()

    if deleted_only:
        cur.execute("SELECT * FROM projects WHERE deleted = 1 ORDER BY id DESC")
    elif active_only:
        cur.execute("SELECT * FROM projects WHERE deleted = 0 ORDER BY id DESC")
    else:
        cur.execute("SELECT * FROM projects ORDER BY id DESC")

    rows = cur.fetchall()
    conn.close()
    return rows

def delete_project(project_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE projects SET deleted = 1 WHERE id = ?", (project_id,))
    conn.commit()
    conn.close()

def restore_project(project_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE projects SET deleted = 0 WHERE id = ?", (project_id,))
    conn.commit()
    conn.close()
