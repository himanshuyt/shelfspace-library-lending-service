
from fastapi import FastAPI

from seed_data import load_books
from fastapi import FastAPI, HTTPException
from schemas import CheckoutRequest
from exceptions import NoCopyAvailableError, LoanNotFoundError

from store import BookRepository, LoanRepository
from library_service import LibraryService


app = FastAPI(
    title="ShelfSpace Library API",
    description="API for managing library books and loans",
    version="1.0.0"
)


book_repository = BookRepository()
loan_repository = LoanRepository()

library_service = LibraryService(
    book_repository,
    loan_repository
)

load_books(book_repository)


@app.get("/")
def home():
    return {
        "message": "Welcome to ShelfSpace Library API"
    }

@app.get("/books")
def get_books():
    all_books = book_repository.list()

    result = []

    for book_record in all_books:
        result.append({
            "title": book_record.title,
            "author": book_record.author,
            "isbn": book_record.isbn
        })

    return result

@app.post("/checkout")
def checkout_book(request: CheckoutRequest):
    try:
        new_loan = library_service.checkout(
            request.isbn,
            request.borrower_name
        )

        return {
            "message": "Book checked out successfully",
            "loan_id": new_loan.loan_id,
            "book_title": new_loan.copy.book.title,
            "borrower_name": new_loan.borrower_name,
            "due_date": new_loan.due_date,
            "returned": new_loan.returned
        }

    except NoCopyAvailableError as error:
        raise HTTPException(status_code=409, detail=str(error))

    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))

@app.get("/loans/{loan_id}")
def get_loan(loan_id: int):
    loan_record = loan_repository.get(loan_id)

    if loan_record is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    return {
        "loan_id": loan_record.loan_id,
        "book_title": loan_record.copy.book.title,
        "borrower_name": loan_record.borrower_name,
        "due_date": loan_record.due_date,
        "returned": loan_record.returned
    }

@app.post("/return/{loan_id}")
def return_book(loan_id: int):
    try:
        loan_record = library_service.return_book(loan_id)

        return {
            "message": "Book returned successfully",
            "loan_id": loan_record.loan_id,
            "returned": loan_record.returned
        }

    except LoanNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

@app.get("/books/search")
def search_books(q: str):
    matching_books = library_service.search_books(q)

    return [
        {
            "title": book_record.title,
            "author": book_record.author,
            "isbn": book_record.isbn
        }
        for book_record in matching_books
    ]
