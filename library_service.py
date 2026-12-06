from datetime import date, timedelta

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
            same_book = copy_record.book.isbn == isbn
            copy_is_available = copy_record.is_available

            if same_book and copy_is_available:
                available_copy = copy_record
                break

        if available_copy is None:
            raise NoCopyAvailableError("No copy available")

        available_copy.is_available = False

        all_loans = self.loan_repository.list()
        loan_count = len(all_loans)
        loan_id = loan_count + 1

        today = date.today()
        loan_period = timedelta(days=14)
        due_date = today + loan_period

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

        borrowed_copy = loan_record.copy
        borrowed_copy.is_available = True

        return loan_record

    def search_books(self, query):
        search_text = query.strip().lower()
        all_books = self.book_repository.list()
        matching_books = []

        if search_text == "":
            return matching_books

        for book_record in all_books:
            title = book_record.title.lower()
            author = book_record.author.lower()
            score = 0

            if title == search_text:
                score = score + 10
            elif search_text in title:
                score = score + 5

            if search_text in author:
                score = score + 3

            if score > 0:
                matching_books.append((score, book_record))

        matching_books.sort(key=lambda result: result[0], reverse=True)

        top_results = []
        for score, book_record in matching_books[:10]:
            top_results.append(book_record)

        return top_results
