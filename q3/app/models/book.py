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
    
    @staticmethod
    def borrow(book_title):
        """
        Decrements the available count if a copy is available.
        Args:
            book_title (str): The title of the book to borrow.
        Returns:
            tuple: (success: bool, message: str)
        """
        book = Book.get_book(book_title)
        if not book:
            return False, "Book not found."

        # Sanity Check 1: Are there available copies?
        if book.available > 0:
            # Use atomic update to safely decrement the count
            book.update(dec__available=1)
            book.reload() # Reload to get the new available count for the message
            
            return True, f"Successfully borrowed '{book_title}'. Available copies remaining: {book.available}"
        else:
            return False, f"'{book_title}' is currently unavailable. Available copies: 0."

    @staticmethod
    def return_book(book_title):
        """
        Increments the available count if the count is not already at max copies.
        Args:
            book_title (str): The title of the book being returned.
        Returns:
            tuple: (success: bool, message: str)
        """
        book = Book.get_book(book_title)
        if not book:
            return False, "Book not found."

        # Sanity Check: Ensure the available count is less than the total copies.
        # This prevents over-returning, ensuring a copy was 'out' before it can be 'returned'.
        if book.available < book.copies:
            # Use atomic update to safely increment the count
            book.update(inc__available=1)
            book.reload() # Reload to get the new available count for the message
            
            return True, f"Successfully returned '{book_title}'. Available copies: {book.available}"
        else:
            # If book.available == book.copies, then all copies are accounted for.
            return False, f"Error: All {book.copies} copies of '{book_title}' are accounted for. Cannot register return."