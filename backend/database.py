"""Database helpers — SQLite by default; MySQL if DB_ENGINE=mysql and reachable."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from config import (
    BASE_DIR,
    DB_ENGINE,
    MYSQL_DATABASE,
    MYSQL_HOST,
    MYSQL_PASSWORD,
    MYSQL_PORT,
    MYSQL_USER,
    SQLITE_PATH,
)

_USE_MYSQL = False
_ACTIVE_ENGINE = "sqlite"


def _sqlite_schema_sql():
    """SQLite-compatible DDL (AUTOINCREMENT + no MySQL-only types)."""
    return """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS patient_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL UNIQUE,
        date_of_birth TEXT NULL,
        gender TEXT NULL,
        phone TEXT NULL,
        notes TEXT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS medical_images (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        original_filename TEXT NOT NULL,
        stored_filename TEXT NOT NULL,
        file_path TEXT NOT NULL,
        modality TEXT NOT NULL,
        mime_type TEXT NOT NULL,
        file_size INTEGER NOT NULL,
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS analysis_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        image_id INTEGER NOT NULL UNIQUE,
        analysis_available INTEGER NOT NULL DEFAULT 0,
        image_type TEXT NOT NULL,
        classification TEXT NULL,
        confidence REAL NULL,
        model_name TEXT NULL,
        message TEXT NULL,
        explanation TEXT NULL,
        condition_information TEXT NULL,
        common_symptoms TEXT NULL,
        suggested_specialist TEXT NULL,
        sources_json TEXT NULL,
        disclaimer TEXT NULL,
        raw_cv_json TEXT NULL,
        raw_nlp_json TEXT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (image_id) REFERENCES medical_images(id) ON DELETE CASCADE
    );
    """


def _try_mysql():
    """Return a MySQL connection if configured and reachable, else None."""
    if DB_ENGINE != "mysql":
        return None
    try:
        import mysql.connector  # optional dependency
    except ImportError:
        return None
    try:
        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE,
        )
        return conn
    except Exception:
        return None


def init_db():
    """Create tables. Prefer MySQL only when explicitly configured and reachable."""
    global _USE_MYSQL, _ACTIVE_ENGINE

    mysql_conn = _try_mysql()
    if mysql_conn is not None:
        _USE_MYSQL = True
        _ACTIVE_ENGINE = "mysql"
        cursor = mysql_conn.cursor()
        schema_path = BASE_DIR / "database" / "schema.sql"
        sql = schema_path.read_text(encoding="utf-8")
        for statement in sql.split(";"):
            stmt = statement.strip()
            if stmt:
                cursor.execute(stmt)
        mysql_conn.commit()
        cursor.close()
        mysql_conn.close()
        return _ACTIVE_ENGINE

    # Default: SQLite (demo-ready when MySQL server is not running)
    _USE_MYSQL = False
    _ACTIVE_ENGINE = "sqlite"
    SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(SQLITE_PATH))
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(_sqlite_schema_sql())
    conn.commit()
    conn.close()
    return _ACTIVE_ENGINE


def get_active_engine():
    return _ACTIVE_ENGINE


@contextmanager
def get_db():
    """Yield a DB connection; caller uses dict-like row access via helpers."""
    if _USE_MYSQL:
        import mysql.connector

        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE,
        )
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    else:
        conn = sqlite3.connect(str(SQLITE_PATH))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


def fetchone_dict(cursor):
    row = cursor.fetchone()
    if row is None:
        return None
    if isinstance(row, dict):
        return row
    if hasattr(row, "keys"):
        return {k: row[k] for k in row.keys()}
    return row


def fetchall_dicts(cursor):
    rows = cursor.fetchall()
    result = []
    for row in rows:
        if isinstance(row, dict):
            result.append(row)
        elif hasattr(row, "keys"):
            result.append({k: row[k] for k in row.keys()})
        else:
            result.append(row)
    return result


def execute(conn, sql, params=None):
    """Execute SQL with ? placeholders (converted for MySQL if needed)."""
    params = params or ()
    if _USE_MYSQL:
        sql = sql.replace("?", "%s")
        cursor = conn.cursor(dictionary=True)
    else:
        cursor = conn.cursor()
    cursor.execute(sql, params)
    return cursor
