from models.users import User
from app import db
from mongoengine.queryset.visitor import Q

class Book(db.Document):

    meta = {'collection': 'books'}
    genres = db.ListField(db.StringField())
    title = db.StringField(required=True, unique=True)
    category = db.StringField()
    url = db.StringField()
    description = db.ListField(db.StringField())
    authors = db.ListField(db.StringField(), required=True)
    pages = db.IntField()
    available = db.IntField()
    copies = db.IntField()

    @staticmethod
    def get_all_books():
        """Retrieves all book documents from the collection ordered by title."""
        return Book.objects.all().order_by('title')

    @staticmethod
    def get_book(title):
        """Retrieves a single book by its title."""
        try:
            return Book.objects.get(title=title)
        except db.DoesNotExist:
            return None

    @staticmethod
    def get_book_category(category_name):
        """Retrieves all books by the same category"""
        return Book.objects.filter(category=category_name).order_by('title')

    @staticmethod
    def create_book(title, authors, **kwargs):
        """Creates a new book if it doesn't already exist."""
        if Book.get_book(title):
            return None  # Book already exists
        book = Book(title=title, authors=authors, **kwargs).save()
        return book
    