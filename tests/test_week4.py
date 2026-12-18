import sqlite3

from fastapi.testclient import TestClient

from app import app
from models import book
from seed_data import load_books
from store import BookRepository


client = TestClient(app)


def test_import_adds_each_isbn_once_and_reports_skipped_count():
    repository = BookRepository()
    first_book = book("Python", "John Smith", "ISBN101")
    duplicate_book = book("Python duplicate", "John Smith", "ISBN101")
    second_book = book("Java", "James Gosling", "ISBN102")

    skipped_count = load_books(
        repository,
        [first_book, duplicate_book, second_book]
    )

    assert skipped_count == 1
    assert len(repository.list()) == 2
    assert len(repository.list_copies()) == 2


def test_import_skips_books_already_in_repository():
    repository = BookRepository()
    first_book = book("Python", "John Smith", "ISBN101")

    assert load_books(repository, [first_book]) == 0
    assert load_books(repository, [first_book]) == 1
    assert len(repository.list()) == 1
    assert len(repository.list_copies()) == 1


def test_health_reports_healthy_when_database_is_reachable():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_health_reports_unavailable_when_database_cannot_be_reached(monkeypatch):
    def unavailable_database():
        raise sqlite3.OperationalError("database is unavailable")

    monkeypatch.setattr("app.get_connection", unavailable_database)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json()["detail"] == "Database unavailable"
