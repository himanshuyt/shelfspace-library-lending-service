from datetime import date, timedelta

from store import BookRepository, LoanRepository
from models import book, copy, loan
from exceptions import NoCopyAvailableError, LoanNotFoundError


class LibraryService:
    def __init__(self, book_repository, loan_repository):
        self.book_repository = book_repository
        self.loan_repository = loan_repository

    def checkout(self, isbn, borrower_name):
        book_record = self.book_repository.get(isbn)

        if book_record is None:
            raise ValueError("Book not found")

        all_copies = self.book_repository.list_copies()
        available_copy = None

        for copy_record in all_copies:
            if copy_record.book.isbn == isbn and copy_record.is_available:
                available_copy = copy_record
                break

        if available_copy is None:
            raise NoCopyAvailableError("No copy available")

        available_copy.is_available = False

        loan_id = len(self.loan_repository.list()) + 1
        due_date = date.today() + timedelta(days=14)

        new_loan = loan(
            loan_id,
            available_copy,
            borrower_name,
            due_date,
            False
        )

        self.loan_repository.add(new_loan)
        return new_loan

    def return_book(self, loan_id):
        loan_record = self.loan_repository.get(loan_id)

        if loan_record is None:
            raise LoanNotFoundError("Loan not found")

        if loan_record.returned:
            raise ValueError("Book already returned")

        loan_record.returned = True
        loan_record.copy.is_available = True

        return loan_record
