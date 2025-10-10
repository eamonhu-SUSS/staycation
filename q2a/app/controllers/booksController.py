from flask_login import login_user, login_required, logout_user, current_user
from flask import Blueprint, request, redirect, render_template, url_for

# from models.forms import BookForm
from models.books import all_books
from models.users import User
# from models.package import Package

booksController = Blueprint('booksController', __name__)

@booksController.route('/')
@booksController.route('/books', methods=["GET"])
def books():
    # Get the category from the query string (?category=teens)
    category = request.args.get("category")

    sorted_books = sorted(all_books, key=lambda b: b['title'].lower())
    # Filter the books based on category (if selected)
    if category and not category == "All":
        filtered_books = [b for b in sorted_books if b["category"].lower() == category.lower()]
    else:
        filtered_books = sorted_books

    # Collect unique categories for the dropdown
    categories = sorted({b["category"] for b in all_books})

    return render_template(
        "books.html",
        panel="BOOK TITLES",
        all_books=filtered_books,
        categories=categories,
        selected_category=category
    )

@booksController.route('/viewBookDetails/<string:title>')
def viewBookDetails(title):
    # Find the book that matches the title
    book = next((b for b in all_books if b["title"] == title), None)
    
    if not book:
        # Handle case where the book isn’t found
        return "Book not found", 404

    # Render a new template for the details page
    return render_template('bookDetails.html', book=book, panel="BOOK DETAILS")


# @package.route("/viewPackageDetail/<hotel_name>")
# def viewPackageDetail(hotel_name):
#     the_package = Package.getPackage(hotel_name=hotel_name)
#     return render_template('packageDetail.html', panel="Package Detail", package=the_package)
