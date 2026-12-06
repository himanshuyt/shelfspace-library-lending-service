
from pydantic import BaseModel


class CheckoutRequest(BaseModel):
    isbn: str
    borrower_name: str
