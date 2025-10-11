from models.users import User
from app import db
from mongoengine.queryset.visitor import Q

class Book(db.Document):

    meta = {'collection': 'loans'}
    member = ''
    book = ''
    borrowDate = db.DateField()
    returnDate = db.DateField()
    renewCount = db.IntField()