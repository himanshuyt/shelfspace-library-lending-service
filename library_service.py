from collections import OrderedDict
from datetime import date, timedelta

from models import book, copy, loan
from exceptions import NoCopyAvailableError, LoanNotFoundError


class LRUCache:
    def __init__(self, max_size=50):
        self.max_size = max_size
        self.cache = OrderedDict()

    def get(self, key):
        if key not in self.cache:
            return None

        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)

        self.cache[key] = value

        if len(self.cache) > self.max_size:
            self.cache.popitem(last=False)

    def clear(self):
        self.cache.clear()


class LibraryService:
    def __init__(self, book_repository, loan_repository):
        self.book_repository = book_repository
        self.loan_repository = loan_repository
        self.search_cache = LRUCache()

    def checkout(self, isbn, borrower_name):
        due_date = date.today() + timedelta(days=14)

        if hasattr(self.book_repository, "checkout"):
            try:
                new_loan = self.book_repository.checkout(
                    isbn,
                    borrower_name,
                    due_date
                )
            except ValueError as error:
                if str(error) == "Book not found":
                    raise
                raise NoCopyAvailableError(str(error))
        else:
            book_record = self.book_repository.get(isbn)

            if book_record is None:
                raise ValueError("Book not found")

            available_copy = None

            for copy_record in self.book_repository.list_copies():
                if copy_record.book.isbn == isbn and copy_record.is_available:
                    available_copy = copy_record
                    break

            if available_copy is None:
                raise NoCopyAvailableError("No copy available")

            available_copy.is_available = False
            loan_id = len(self.loan_repository.list()) + 1
            new_loan = loan(
                loan_id,
                available_copy,
                borrower_name,
                due_date,
                False
            )
            self.loan_repository.add(new_loan)

        self.search_cache.clear()
        return new_loan

    def return_book(self, loan_id):
        if hasattr(self.loan_repository, "return_loan"):
            try:
                loan_record = self.loan_repository.return_loan(loan_id)
            except ValueError as error:
                if str(error) == "Loan not found":
                    raise LoanNotFoundError(str(error))
                raise
        else:
            loan_record = self.loan_repository.get(loan_id)

            if loan_record is None:
                raise LoanNotFoundError("loan not found")

            if loan_record.returned:
                raise ValueError("book already returned")

            loan_record.returned = True
            loan_record.copy.is_available = True

        self.search_cache.clear()
        return loan_record

    def search_books(self, query):
        query = query.strip().lower()
        cached_results = self.search_cache.get(query)

        if cached_results is not None:
            return cached_results

        scored_books = []

        for book_record in self.book_repository.list():
            title = book_record.title.lower()
            author = book_record.author.lower()
            score = 0

            if title == query:
                score += 10
            elif query in title:
                score += 5

            if query in author:
                score += 3

            if score > 0:
                scored_books.append((score, book_record))

        scored_books.sort(key=lambda item: item[0], reverse=True)

        results = [
            book_record
            for score, book_record in scored_books[:10]
        ]

        self.search_cache.put(query, results)
        return results
