from fastapi.testclient import TestClient

from app import create_app


def create_test_client():
    app = create_app()
    client = TestClient(app)
    return app, client


def test_checkout_success():
    app, client = create_test_client()

    response = client.post(
        "/checkout",
        json={"isbn": "1001", "borrower_name": "Rahul"}
    )

    assert response.status_code == 200
    assert response.json()["borrower_name"] == "Rahul"
    assert response.json()["returned"] is False


def test_checkout_with_no_copies_returns_409():
    app, client = create_test_client()
    all_copies = app.state.book_repository.list_copies()

    for copy_record in all_copies:
        if copy_record.book.isbn == "1001":
            copy_record.is_available = False

    response = client.post(
        "/checkout",
        json={"isbn": "1001", "borrower_name": "Rahul"}
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "No copy available"


def test_unknown_loan_returns_404():
    app, client = create_test_client()

    response = client.get("/loans/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Loan not found"


def test_search_puts_exact_title_first():
    app, client = create_test_client()

    response = client.get("/books/search", params={"q": "harry potter"})

    assert response.status_code == 200
    results = response.json()
    assert len(results) >= 2
    assert results[0]["title"] == "Harry Potter"
    assert results[1]["title"] == "Harry Potter and the Chamber of Secrets"


def test_common_search_word_returns_multiple_books():
    app, client = create_test_client()

    response = client.get("/books/search", params={"q": "the"})

    assert response.status_code == 200
    results = response.json()
    assert len(results) > 1
    assert len(results) <= 10


def test_return_endpoint():
    app, client = create_test_client()

    checkout_response = client.post(
        "/checkout",
        json={"isbn": "1001", "borrower_name": "Rahul"}
    )
    loan_id = checkout_response.json()["loan_id"]

    return_response = client.post(f"/return/{loan_id}")

    assert return_response.status_code == 200
    assert return_response.json()["returned"] is True
