from datetime import datetime, timedelta
import random
from models.users import User
from models.book import Book
from app import db

class Loan(db.Document):

    meta = {'collection': 'loans'}
    member = db.ReferenceField(User, required=True)
    book = db.ReferenceField(Book, required=True)
    borrowDate = db.DateTimeField(required=True)
    returnDate = db.DateTimeField()
    renewCount = db.IntField(default=0)

    @staticmethod
    def create_loan(borrowDate, user, book):
        """Create a loan object with required borrowDate, user and book"""
        existing = Loan.objects(member=user, book=book, returnDate=None).first()
        if existing: # Check for unreturned loan
            return None

        book_result = Book.borrow(book.title)

        if not book_result:
            return None

        loan = Loan(member=user, book=book, borrowDate=borrowDate).save().reload() # Save loan to database
        return loan

    @staticmethod
    def borrow_date_generator():
        """Generate the random 10-20 days"""
        random_days = timedelta(days=random.randint(10, 20))
        date = datetime.now() - random_days
        return date

    @staticmethod
    def retrieve_all_loans(user):
        """Retrieve all loans by user"""
        try:
            return Loan.objects(member=user)
        except Loan.DoesNotExist:
            return None

    @staticmethod
    def retrieve_loan(user, title):
        """Retrieve a specific loan by user and title"""
        book = Book.get_book(title)
        try:
            return Loan.objects.get(member=user, book=book)
        except Loan.DoesNotExist:
            return None

    @staticmethod
    def renew_loan(loan_id):
        """Renew a loan and input a new borrowDate"""
        loan = Loan.get_loan_by_id(loan_id)

        loan.renewCount += 1
        loan.borrowDate = Loan.borrow_date_generator()
        
        loan = loan.save().reload()

        return loan

    @staticmethod
    def return_loan(loan_id):
        """Return the loan by calling return_book"""
        loan = Loan.get_loan_by_id(loan_id)

        result = Book.return_book(loan.book.title)
        if not result:
            return None

        loan.returnDate = datetime.now()
        loan = loan.save().reload()

        return loan

    @staticmethod
    def delete_loan(loan_id):
        """Delete the loan from MongoDB database"""
        loan = Loan.get_loan_by_id(loan_id)

        if loan.returnDate:
            loan.delete()
            return True

        return False
    
    @staticmethod
    def get_loan_by_id(loan_id):
        """Helper function to get loan reference by its id"""
        loan = Loan.objects(id=loan_id).first()
        return loan
        
