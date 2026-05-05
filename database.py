"""Database helper functions for the Personal Expense Tracker."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Iterable

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "instance" / "expenses.db"


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection with dictionary-like rows."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Create database tables if they do not exist."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_date TEXT NOT NULL,
                transaction_type TEXT NOT NULL CHECK(transaction_type IN ('income', 'expense')),
                category TEXT NOT NULL,
                description TEXT,
                amount REAL NOT NULL CHECK(amount > 0),
                payment_method TEXT DEFAULT 'Cash',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS idx_transactions_date
            ON transactions(transaction_date);

            CREATE INDEX IF NOT EXISTS idx_transactions_type
            ON transactions(transaction_type);

            CREATE INDEX IF NOT EXISTS idx_transactions_category
            ON transactions(category);
            """
        )


def run_query(query: str, params: Iterable[Any] = ()) -> list[sqlite3.Row]:
    """Run a SELECT query and return rows."""
    with get_connection() as conn:
        return conn.execute(query, tuple(params)).fetchall()


def run_action(query: str, params: Iterable[Any] = ()) -> int:
    """Run INSERT/UPDATE/DELETE and return the last row id."""
    with get_connection() as conn:
        cursor = conn.execute(query, tuple(params))
        conn.commit()
        return int(cursor.lastrowid or 0)
