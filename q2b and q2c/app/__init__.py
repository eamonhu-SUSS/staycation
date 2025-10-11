from flask import Flask
from flask_mongoengine import MongoEngine, Document
from flask_login import LoginManager
from models.books import all_books

import pymongo

def create_app():
    app = Flask(__name__)
    app.config['MONGODB_SETTINGS'] = {
        'db':'staycation',
        'host':'localhost'
    }
    app.static_folder = 'assets'
    db = MongoEngine(app)

    app.config['SECRET_KEY'] = '9OLWxND4o83j4K4iuopO'
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = "Please login or register first to get an account."
    return app, db, login_manager

def initialise_db_data():
    """
    Checks if the Book collection is empty. 
    If empty, populates it using the global 'all_books' data.
    """
    from models.book import Book
    with app.app_context():
        # Check the count of documents in the Book collection
        book_count = Book.objects.count()
        
        if book_count == 0:
            print("Book collection is empty. Populating with initial data...")
            books_created = 0
            
            for book_data in all_books:
                # Extract required fields
                title = book_data.pop('title')
                authors = book_data.pop('authors')
                
                # Use the existing create_book static method to insert data
                new_book = Book.create_book(title=title, authors=authors, **book_data)
                
                if new_book:
                    books_created += 1
            
            print(f"Database initialization complete. {books_created} books created.")
        else:
            print(f"Book collection already contains {book_count} documents. Skipping initialization.")

app, db, login_manager = create_app()
initialise_db_data()


