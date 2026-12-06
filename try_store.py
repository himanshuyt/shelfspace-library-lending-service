from models import book
from store import BookRepository
repo=BookRepository()
book1=book("haary potter","jw","101")
book2=book("atomic habit","james","102")
book3=book("rich dad","robert","103")
repo.add(book1)
repo.add(book2)
repo.add(book3)
found_book=repo.get("102")
if found_book is not None:
    print("book found")
    print("title:",found_book.title)
    print("author::",found_book.author)
    print("isbn:",found_book.isbn)
else:
    print("book not found")
print("\nAll books:")
all_books=repo.list()
for book in all_books:
    print("--------------------")
    print("Title:", book.title)

    print("Author:", book.author)

    print("ISBN:", book.isbn)


