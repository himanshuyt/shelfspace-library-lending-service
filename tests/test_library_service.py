from datetime import date, timedelta

import pytest

from models import book, copy
from store import BookRepository, LoanRepository
from library_service import LibraryService
from exceptions import NoCopyAvailableError, LoanNotFoundError


def create_library():
    book_repo = BookRepository()
    loan_repo = LoanRepository()

    library = LibraryService(book_repo, loan_repo)

    book1 = book("Harry Potter", "J.K. Rowling", "101")
    copy1 = copy(1, book1, True)
    copy2 = copy(2, book1, True)

    book_repo.add(book1)
    book_repo.add_copy(copy1)
    book_repo.add_copy(copy2)

    return library, book_repo, loan_repo, copy1, copy2


def test_checkout_book():
    library, book_repo, loan_repo, copy1, copy2 = create_library()

    loan_record = library.checkout("101", "rahul")

    assert loan_record.borrower_name == "rahul"
    assert loan_record.copy == copy1
    assert loan_record.copy.is_available is False
    assert loan_record.returned is False


def test_checkout_due_date():
    library, book_repo, loan_repo, copy1, copy2 = create_library()

    loan_record = library.checkout("101", "rahul")

    today = date.today()
    loan_period = timedelta(days=14)
    expected_date = today + loan_period

    assert loan_record.due_date == expected_date


def test_no_copy_available():
    library, book_repo, loan_repo, copy1, copy2 = create_library()

    copy2.is_available = False

    library.checkout("101", "rahul")

    with pytest.raises(NoCopyAvailableError):
        library.checkout("101", "amit")


def test_return_book():
    library, book_repo, loan_repo, copy1, copy2 = create_library()

    loan_record = library.checkout("101", "rahul")
    library.return_book(loan_record.loan_id)

    assert loan_record.returned is True
    assert copy1.is_available is True


def test_invalid_loan():
    library, book_repo, loan_repo, copy1, copy2 = create_library()

    with pytest.raises(LoanNotFoundError):
        library.return_book(999)


def test_return_book_twice():
    library, book_repo, loan_repo, copy1, copy2 = create_library()

    loan_record = library.checkout("101", "rahul")
    library.return_book(loan_record.loan_id)

    with pytest.raises(ValueError):
        library.return_book(loan_record.loan_id)
