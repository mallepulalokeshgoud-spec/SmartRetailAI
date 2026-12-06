import sqlite3
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Existing SQLite database
DATABASE_PATH = BASE_DIR / "data" / "inventory.db"


def get_db_connection():
    connection = sqlite3.connect(
        DATABASE_PATH,
        check_same_thread=False
    )

    connection.row_factory = sqlite3.Row

    return connection


def get_db():
    connection = get_db_connection()

    try:
        yield connection

    finally:
        connection.close()