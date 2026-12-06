from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from models import book, copy
from store import BookRepository, LoanRepository
from library_service import LibraryService
from exceptions import NoCopyAvailableError, LoanNotFoundError


class CheckoutRequest(BaseModel):
    isbn: str
    borrower_name: str


def book_to_dict(book_record):
    return {
        "isbn": book_record.isbn,
        "title": book_record.title,
        "author": book_record.author
    }


def loan_to_dict(loan_record):
    return {
        "loan_id": loan_record.loan_id,
        "isbn": loan_record.copy.book.isbn,
        "book_title": loan_record.copy.book.title,
        "borrower_name": loan_record.borrower_name,
        "due_date": loan_record.due_date.isoformat(),
        "returned": loan_record.returned
    }


def create_app():
    app = FastAPI(title="ShelfSpace Library API")

    book_repository = BookRepository()
    loan_repository = LoanRepository()
    library = LibraryService(book_repository, loan_repository)

    sample_books = [
        ("Harry Potter", "J.K. Rowling"),
        ("Harry Potter and the Chamber of Secrets", "J.K. Rowling"),
        ("Harry Potter and the Prisoner of Azkaban", "J.K. Rowling"),
        ("The Hobbit", "J.R.R. Tolkien"),
        ("The Lord of the Rings", "J.R.R. Tolkien"),
        ("The Fellowship of the Ring", "J.R.R. Tolkien"),
        ("A Game of Thrones", "George R.R. Martin"),
        ("A Clash of Kings", "George R.R. Martin"),
        ("The Winds of Winter", "George R.R. Martin"),
        ("The Alchemist", "Paulo Coelho"),
        ("The Silent Patient", "Alex Michaelides"),
        ("Atomic Habits", "James Clear"),
        ("The Power of Habit", "Charles Duhigg"),
        ("Deep Work", "Cal Newport"),
        ("Clean Code", "Robert C. Martin"),
        ("The Pragmatic Programmer", "Andrew Hunt"),
        ("Python Crash Course", "Eric Matthes"),
        ("Learning Python", "Mark Lutz"),
        ("The Great Gatsby", "F. Scott Fitzgerald"),
        ("To Kill a Mockingbird", "Harper Lee")
    ]

    copy_id = 1
    for index, book_details in enumerate(sample_books):
        title = book_details[0]
        author = book_details[1]
        isbn = str(1001 + index)
        book_record = book(title, author, isbn)
        book_repository.add(book_record)

        first_copy = copy(copy_id, book_record, True)
        book_repository.add_copy(first_copy)
        copy_id = copy_id + 1

        if index % 3 == 0:
            second_copy = copy(copy_id, book_record, True)
            book_repository.add_copy(second_copy)
            copy_id = copy_id + 1

    app.state.book_repository = book_repository
    app.state.loan_repository = loan_repository
    app.state.library = library

    @app.get("/")
    def home():
        return {"message": "ShelfSpace Library API is running"}

    @app.get("/books")
    def get_books():
        all_books = book_repository.list()
        results = []

        for book_record in all_books:
            results.append(book_to_dict(book_record))

        return results

    @app.get("/books/search")
    def search_books(q: str):
        matching_books = library.search_books(q)
        results = []

        for book_record in matching_books:
            results.append(book_to_dict(book_record))

        return results

    @app.post("/checkout")
    def checkout_book(request: CheckoutRequest):
        try:
            new_loan = library.checkout(request.isbn, request.borrower_name)
            return loan_to_dict(new_loan)
        except NoCopyAvailableError as error:
            raise HTTPException(status_code=409, detail=str(error))
        except ValueError as error:
            raise HTTPException(status_code=404, detail=str(error))

    @app.post("/return/{loan_id}")
    def return_book(loan_id: int):
        try:
            returned_loan = library.return_book(loan_id)
            return loan_to_dict(returned_loan)
        except LoanNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error))
        except ValueError as error:
            raise HTTPException(status_code=409, detail=str(error))

    @app.get("/loans/{loan_id}")
    def get_loan(loan_id: int):
        loan_record = loan_repository.get(loan_id)

        if loan_record is None:
            raise HTTPException(status_code=404, detail="Loan not found")

        return loan_to_dict(loan_record)

    return app


app = create_app()
