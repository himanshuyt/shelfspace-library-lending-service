from store import BookRepository
from seed_data import load_books

book_repository = BookRepository()

load_books(book_repository)

print("Total books:", len(book_repository.list()))
print("Total copies:", len(book_repository.list_copies()))

for book_record in book_repository.list():
    print(book_record.title)