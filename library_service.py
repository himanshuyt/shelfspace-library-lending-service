from datetime import date,timedelta
from models import book,copy,loan
from exceptions import NoCopyAvailableError,LoanNotFoundError

class LibraryService:
    def __init__(self,book_repository,loan_repository):
        self.book_repository=book_repository
        self.loan_repository=loan_repository


    def checkout(self,isbn,borrower_name):
        
        book=self.book_repository.get(isbn)
        if book is None:
            raise ValueError("Book not found")
        all_copies=self.book_repository.list_copies()
        available_copy=None
        for copy in all_copies:
            if copy.book.isbn==isbn and copy.is_available:
                available_copy=copy
                break
        if available_copy is None:
            raise NoCopyAvailableError("No copy available")
        available_copy.is_available=False
        loan_id=len(self.loan_repository.list())+1
        due_date = date.today()+timedelta(days=14)
        new_loan=loan(loan_id,available_copy,borrower_name,due_date,False)
        self.loan_repository.add(new_loan)
        return new_loan

    def return_book(self,loan_id):
        loan=self.loan_repository.get(loan_id)
        if loan is None:
            raise LoanNotFoundError("loan not found")
        if loan.returned:
            raise ValueError("book already returned")
        loan.returned=True
        loan.copy.is_available=True
        return loan
    
    def search_books(self, query):
        query = query.strip().lower()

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

        return [
            book_record
            for score, book_record in scored_books[:10]
        ]

