from datetime import date
import sqlite3

from database import get_connection
from models import book, copy, loan


class BookRepository:
    def __init__(self):
        self.books = {}
        self.copies = {}

    def add(self, book):
        self.books[book.isbn] = book

    def get(self, isbn):
        return self.books.get(isbn)

    def list(self):
        return list(self.books.values())

    def add_copy(self, copy):
        self.copies[copy.copy_id] = copy

    def get_copy(self, copy_id):
        return self.copies.get(copy_id)

    def list_copies(self):
        return list(self.copies.values())


class LoanRepository:
    def __init__(self):
        self.loans = {}

    def add(self, loan):
        self.loans[loan.loan_id] = loan

    def get(self, loan_id):
        return self.loans.get(loan_id)

    def list(self):
        return list(self.loans.values())


class SqliteBookRepository:
    def __init__(self, database_path=None):
        self.database_path = database_path
        self.list_calls = 0

    def add(self, book_record):
        connection = get_connection(self.database_path)
        connection.execute(
            "INSERT OR REPLACE INTO books (isbn, title, author) VALUES (?, ?, ?)",
            (book_record.isbn, book_record.title, book_record.author)
        )
        connection.commit()
        connection.close()

    def get(self, isbn):
        connection = get_connection(self.database_path)
        row = connection.execute(
            "SELECT isbn, title, author FROM books WHERE isbn = ?",
            (isbn,)
        ).fetchone()
        connection.close()

        if row is None:
            return None

        return book(row[1], row[2], row[0])

    def list(self):
        self.list_calls += 1
        connection = get_connection(self.database_path)
        rows = connection.execute(
            "SELECT isbn, title, author FROM books ORDER BY isbn"
        ).fetchall()
        connection.close()
        return [book(row[1], row[2], row[0]) for row in rows]

    def add_copy(self, copy_record):
        connection = get_connection(self.database_path)
        connection.execute(
            "INSERT OR IGNORE INTO copies (copy_id, isbn, is_available) VALUES (?, ?, ?)",
            (copy_record.copy_id, copy_record.book.isbn, int(copy_record.is_available))
        )
        connection.commit()
        connection.close()

    def get_copy(self, copy_id):
        connection = get_connection(self.database_path)
        row = connection.execute(
            """SELECT copies.copy_id, copies.is_available, books.isbn,
                      books.title, books.author
               FROM copies JOIN books ON copies.isbn = books.isbn
               WHERE copies.copy_id = ?""",
            (copy_id,)
        ).fetchone()
        connection.close()

        if row is None:
            return None

        book_record = book(row[3], row[4], row[2])
        return copy(row[0], book_record, bool(row[1]))

    def list_copies(self):
        connection = get_connection(self.database_path)
        rows = connection.execute(
            """SELECT copies.copy_id, copies.is_available, books.isbn,
                      books.title, books.author
               FROM copies JOIN books ON copies.isbn = books.isbn
               ORDER BY copies.copy_id"""
        ).fetchall()
        connection.close()

        return [
            copy(row[0], book(row[3], row[4], row[2]), bool(row[1]))
            for row in rows
        ]

    def checkout(self, isbn, borrower_name, due_date):
        connection = get_connection(self.database_path)

        try:
            connection.execute("BEGIN IMMEDIATE")

            book_row = connection.execute(
                "SELECT isbn, title, author FROM books WHERE isbn = ?",
                (isbn,)
            ).fetchone()

            if book_row is None:
                raise ValueError("Book not found")

            copy_row = connection.execute(
                """SELECT copy_id FROM copies
                   WHERE isbn = ? AND is_available = 1
                   ORDER BY copy_id LIMIT 1""",
                (isbn,)
            ).fetchone()

            if copy_row is None:
                raise ValueError("No copy available")

            copy_id = copy_row[0]

            updated = connection.execute(
                "UPDATE copies SET is_available = 0 WHERE copy_id = ? AND is_available = 1",
                (copy_id,)
            )

            if updated.rowcount != 1:
                raise ValueError("No copy available")

            cursor = connection.execute(
                """INSERT INTO loans (copy_id, borrower_name, due_date, returned)
                   VALUES (?, ?, ?, 0)""",
                (copy_id, borrower_name, due_date.isoformat())
            )

            connection.commit()

            book_record = book(book_row[1], book_row[2], book_row[0])
            copy_record = copy(copy_id, book_record, False)
            return loan(cursor.lastrowid, copy_record, borrower_name, due_date, False)

        except sqlite3.IntegrityError:
            connection.rollback()
            raise ValueError("No copy available")
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


class SqliteLoanRepository:
    def __init__(self, database_path=None):
        self.database_path = database_path

    def add(self, loan_record):
        connection = get_connection(self.database_path)
        connection.execute(
            """INSERT INTO loans (loan_id, copy_id, borrower_name, due_date, returned)
               VALUES (?, ?, ?, ?, ?)""",
            (
                loan_record.loan_id,
                loan_record.copy.copy_id,
                loan_record.borrower_name,
                loan_record.due_date.isoformat(),
                int(loan_record.returned)
            )
        )
        connection.commit()
        connection.close()

    def get(self, loan_id):
        connection = get_connection(self.database_path)
        row = connection.execute(
            """SELECT loans.loan_id, loans.copy_id, loans.borrower_name,
                      loans.due_date, loans.returned, copies.is_available,
                      books.isbn, books.title, books.author
               FROM loans
               JOIN copies ON loans.copy_id = copies.copy_id
               JOIN books ON copies.isbn = books.isbn
               WHERE loans.loan_id = ?""",
            (loan_id,)
        ).fetchone()
        connection.close()

        if row is None:
            return None

        book_record = book(row[7], row[8], row[6])
        copy_record = copy(row[1], book_record, bool(row[5]))
        return loan(
            row[0],
            copy_record,
            row[2],
            date.fromisoformat(row[3]),
            bool(row[4])
        )

    def list(self):
        connection = get_connection(self.database_path)
        loan_ids = [
            row[0] for row in connection.execute(
                "SELECT loan_id FROM loans ORDER BY loan_id"
            ).fetchall()
        ]
        connection.close()
        return [self.get(loan_id) for loan_id in loan_ids]

    def return_loan(self, loan_id):
        connection = get_connection(self.database_path)

        try:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT copy_id, returned FROM loans WHERE loan_id = ?",
                (loan_id,)
            ).fetchone()

            if row is None:
                raise ValueError("Loan not found")

            if row[1]:
                raise ValueError("book already returned")

            connection.execute(
                "UPDATE loans SET returned = 1 WHERE loan_id = ?",
                (loan_id,)
            )
            connection.execute(
                "UPDATE copies SET is_available = 1 WHERE copy_id = ?",
                (row[0],)
            )
            connection.commit()

        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

        return self.get(loan_id)
