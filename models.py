from dataclasses import dataclass
from datetime import date


@dataclass
class book:
    title: str
    author: str
    isbn: str


@dataclass
class copy:
    copy_id: int
    book: book
    is_available: bool


@dataclass
class loan:
    loan_id: int
    copy: copy
    borrower_name: str
    due_date: date
    returned: bool
