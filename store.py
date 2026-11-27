class BookRepository:
    def __init__(self):
        self.books = {}
        self.copies = {}

    def add(self, book):
        self.books[book.isbn] = book

    def get(self, isbn):
        if isbn in self.books:
            return self.books[isbn]
        else:
            return None

    def list(self):
        all_books = []
        for isbn in self.books:
            book = self.books[isbn]
            all_books.append(book)
        return all_books

    def add_copy(self, copy):
        self.copies[copy.copy_id] = copy

    def get_copy(self, copy_id):
        if copy_id in self.copies:
            return self.copies[copy_id]
        else:
            return None

    def list_copies(self):
        all_copies = []
        for copy_id in self.copies:
            copy = self.copies[copy_id]
            all_copies.append(copy)
        return all_copies


class LoanRepository:
    def __init__(self):
        self.loans = {}

    def add(self, loan):
        self.loans[loan.loan_id] = loan

    def get(self, loan_id):
        if loan_id in self.loans:
            return self.loans[loan_id]
        else:
            return None

    def list(self):
        all_loans = []
        for loan_id in self.loans:
            loan = self.loans[loan_id]
            all_loans.append(loan)
        return all_loans
