from flask_login import login_user, login_required, logout_user, current_user
from flask import Blueprint, request, redirect, render_template, url_for

from models.users import User
from models.book import Book

booksController = Blueprint('booksController', __name__)

@booksController.route('/')
@booksController.route('/books', methods=["GET"])
def books():
    all_books = Book.get_all_books()
    # Get the category from the query string (?category=teens)
    category = request.args.get("category")

    # Filter the books based on category (if selected)
    if category and not category == "All":
        filtered_books = Book.get_book_category(category)
    else:
        filtered_books = all_books

    return render_template(
        "books.html",
        panel="BOOK TITLES",
        all_books=filtered_books
    )

@booksController.route('/viewBookDetails/<string:title>')
def viewBookDetails(title):
    # Find the book that matches the title
    book = Book.get_book(title)
    
    if not book:
        # Handle case where the book isn’t found
        return "Book not found", 404

    # Render a new template for the details page
    return render_template('bookDetails.html', book=book, panel="BOOK DETAILS")