class BookRepository:
    def __init__(self):
        self.books={}
        self.copies={}

    #add a book
    def add(self,book):
        self.books[book.isbn]=book

    #find a book
    def get(self,isbn):
        return self.books.get(isbn)

    #show all books
    def list(self):
        return list(self.books.values())

    #add a physical copy
    def add_copy(self,copy):
        self.copies[copy.copy_id] = copy

    #find a physical copy
    def get_copy(self,copy_id):
        return self.copies.get(copy_id)

    #show all the copies
    def list_copies(self):
        return list(self.copies.values())


class LoanRepository:
    def __init__(self):
        self.loans={}

    #add a loan
    def add(self,loan):
        self.loans[loan.loan_id]=loan

    #find a loan
    def get(self,loan_id):
        return self.loans.get(loan_id)

    #show all loans
    def list(self):
        return list(self.loans.values())    