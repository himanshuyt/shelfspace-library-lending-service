from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
import os
import tempfile

import pytest

from database import initialize_database
from exceptions import NoCopyAvailableError
from library_service import LibraryService
from models import book, copy
from store import SqliteBookRepository, SqliteLoanRepository


@pytest.fixture
def library():
    temporary_file = tempfile.NamedTemporaryFile(delete=False)
    database_path = temporary_file.name
    temporary_file.close()

    initialize_database(database_path)

    book_repository = SqliteBookRepository(database_path)
    loan_repository = SqliteLoanRepository(database_path)
    library_service = LibraryService(book_repository, loan_repository)

    book_record = book("Python Programming", "John Smith", "ISBN001")
    book_repository.add(book_record)
    book_repository.add_copy(copy(1, book_record, True))

    yield library_service, book_repository, loan_repository, database_path

    os.remove(database_path)


def test_sqlite_data_is_saved(library):
    service, book_repository, loan_repository, database_path = library

    book_repository.add(book("Java Programming", "James Gosling", "ISBN002"))

    new_repository = SqliteBookRepository(database_path)
    assert new_repository.get("ISBN002").title == "Java Programming"


def test_search_cache_avoids_database_call(library):
    service, book_repository, loan_repository, database_path = library

    first_result = service.search_books("python")
    first_call_count = book_repository.list_calls

    second_result = service.search_books("python")

    assert first_result == second_result
    assert book_repository.list_calls == first_call_count


def test_cache_is_cleared_after_checkout_and_return(library):
    service, book_repository, loan_repository, database_path = library

    service.search_books("python")
    first_call_count = book_repository.list_calls

    loan_record = service.checkout("ISBN001", "Rahul")
    service.search_books("python")

    assert book_repository.list_calls == first_call_count + 1

    service.return_book(loan_record.loan_id)
    service.search_books("python")

    assert book_repository.list_calls == first_call_count + 2


def test_sold_out_with_real_database(library):
    service, book_repository, loan_repository, database_path = library

    service.checkout("ISBN001", "Rahul")

    with pytest.raises(NoCopyAvailableError):
        service.checkout("ISBN001", "Aman")


def test_two_concurrent_checkouts_only_one_succeeds(library):
    service, book_repository, loan_repository, database_path = library

    def checkout(borrower_name):
        try:
            service.checkout("ISBN001", borrower_name)
            return "success"
        except NoCopyAvailableError:
            return "failed"

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(checkout, ["Rahul", "Aman"]))

    assert results.count("success") == 1
    assert results.count("failed") == 1

    connection = __import__("sqlite3").connect(database_path)
    active_loans = connection.execute(
        "SELECT COUNT(*) FROM loans WHERE returned = 0"
    ).fetchone()[0]
    connection.close()

    assert active_loans == 1
