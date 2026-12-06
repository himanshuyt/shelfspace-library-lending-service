
from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_checkout_success():
    response = client.post(
        "/checkout",
        json={
            "isbn": "ISBN001",
            "borrower_name": "Rahul"
        }
    )

    assert response.status_code == 200
    assert response.json()["borrower_name"] == "Rahul"


def test_no_copy_available():
    first = client.post(
        "/checkout",
        json={
            "isbn": "ISBN002",
            "borrower_name": "Aman"
        }
    )

    second = client.post(
        "/checkout",
        json={
            "isbn": "ISBN002",
            "borrower_name": "Rohit"
        }
    )

    assert first.status_code == 200
    assert second.status_code == 409


def test_unknown_loan():
    response = client.get("/loans/999")

    assert response.status_code == 404


def test_search_exact_title_first():
    response = client.get(
        "/books/search?q=Python Programming"
    )

    assert response.status_code == 200
    assert response.json()[0]["title"] == "Python Programming"


def test_search_returns_multiple_results():
    response = client.get("/books/search?q=Python")

    assert response.status_code == 200
    assert len(response.json()) > 1
