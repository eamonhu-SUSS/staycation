from datetime import datetime, timedelta
from random import Random
from models.users import User
from models.book import Book
from app import db
from mongoengine.queryset.visitor import Q

class Loan(db.Document):

    meta = {'collection': 'loans'}
    member = db.ReferenceField(User, required=True)
    book = db.ReferenceField(Book, required=True)
    borrowDate = db.DateTimeField(required=True)
    returnDate = db.DateTimeField()
    renewCount = db.IntField(default=0)

    @staticmethod
    def create_loan(borrowDate, user, book):
        existing = Loan.objects(member=user, book=book, returnDate=None).first()
        if existing: # Check for unreturned loan
            return None

        Book.borrow(book.title)
        loan = Loan(member=user, book=book, borrowDate=borrowDate).save() # Save loan to database
        return loan

    @staticmethod
    def retrieve_all_loans(user):
        try:
            return Loan.objects(member=user)
        except Loan.DoesNotExist:
            return None

    @staticmethod
    def retrieve_loan(user, title):
        """Retrieve a specific loan by its ID."""
        book = Book.get_book(title)
        try:
            return Loan.objects.get(member=user, book=book)
        except Loan.DoesNotExist:
            return None

    @staticmethod
    def renew_loan(loan_id):
        loan = Loan.get_loan_by_id(loan_id)

        loan.renewCount += 1
        loan.borrowDate = datetime.now()
        loan = loan.save()

        return loan

    @staticmethod
    def return_loan(loan_id):
        loan = Loan.get_loan_by_id(loan_id)

        Book.return_book(loan.book.title)
        loan.returnDate = datetime.now()
        loan = loan.save()

        return loan

    @staticmethod
    def delete_loan(loan_id):
        loan = Loan.get_loan_by_id(loan_id)

        if loan.returnDate:
            loan.delete()
            return True

        return False
    
    @staticmethod
    def get_loan_by_id(loan_id):
        loan = Loan.objects(id=loan_id).first()
        return loan
        
