from flask_login import login_user, login_required, logout_user, current_user
from flask import Blueprint, request, redirect, render_template, url_for, flash

from models.users import User
from models.book import Book
from models.loan import Loan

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

@booksController.route('/borrow/<string:title>', methods=['POST'])
@login_required
def borrowBook(title):
    date = Loan.borrow_date_generator()
    user = current_user.id
    book = Book.get_book(title)
    loan = Loan.create_loan(book=book, user=user, borrowDate=date)

    if loan:
        flash(f"Successfully borrowed '{title}'. Available copies remaining: {loan.book.available}", "success")
    else:
        flash("Error: This book has either already been loaned by you, or there are no available copies left. Please try again", "danger")

    return redirect(url_for("booksController.viewBookDetails", title=title))
