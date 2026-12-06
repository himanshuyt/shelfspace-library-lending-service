
from models import book, copy



def load_books(book_repository):
    books = [
        book("Python Programming", "John Smith", "ISBN001"),
        book("Advanced Python Programming", "David Brown", "ISBN002"),
        book("Python for Beginners", "John Smith", "ISBN003"),
        book("Learning Python", "Mark Lutz", "ISBN004"),
        book("Java Programming", "James Gosling", "ISBN005"),
        book("Advanced Java Programming", "Herbert Schildt", "ISBN006"),
        book("Java for Beginners", "John Smith", "ISBN007"),
        book("C Programming", "Dennis Ritchie", "ISBN008"),
        book("C++ Programming", "Bjarne Stroustrup", "ISBN009"),
        book("Data Structures in Python", "Mark Lutz", "ISBN010"),
        book("Data Structures and Algorithms", "Thomas Cormen", "ISBN011"),
        book("Algorithms in Python", "John Smith", "ISBN012"),
        book("Machine Learning Basics", "David Brown", "ISBN013"),
        book("Advanced Machine Learning", "Peter Norvig", "ISBN014"),
        book("Artificial Intelligence", "Stuart Russell", "ISBN015"),
        book("Web Development with Python", "John Smith", "ISBN016"),
        book("Web Development Basics", "David Brown", "ISBN017"),
        book("Database Management Systems", "Raghu Ramakrishnan", "ISBN018"),
        book("Computer Networks", "Andrew Tanenbaum", "ISBN019"),
        book("Operating System Concepts", "Abraham Silberschatz", "ISBN020")
    ]

    copy_id = 1

    for book_record in books:
        book_repository.add(book_record)

        book_copy = copy(
            copy_id,
            book_record,
            True
        )

        book_repository.add_copy(book_copy)
        copy_id += 1
