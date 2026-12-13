import os
import sqlite3


DATABASE_PATH = os.getenv("DATABASE_PATH", "shelfspace.db")


def get_connection(database_path=None):
    connection = sqlite3.connect(
        database_path or DATABASE_PATH,
        timeout=10
    )
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(database_path=None):
    connection = get_connection(database_path)

    connection.executescript("""
        CREATE TABLE IF NOT EXISTS books (
            isbn TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            author TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS copies (
            copy_id INTEGER PRIMARY KEY,
            isbn TEXT NOT NULL,
            is_available INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (isbn) REFERENCES books(isbn)
        );

        CREATE TABLE IF NOT EXISTS loans (
            loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            copy_id INTEGER NOT NULL,
            borrower_name TEXT NOT NULL,
            due_date TEXT NOT NULL,
            returned INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (copy_id) REFERENCES copies(copy_id)
        );

        CREATE UNIQUE INDEX IF NOT EXISTS one_active_loan_per_copy
        ON loans(copy_id)
        WHERE returned = 0;
    """)

    connection.commit()
    connection.close()
