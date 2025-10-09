from flask_login import login_user, login_required, logout_user, current_user
from flask import Blueprint, request, redirect, render_template, url_for

# from models.forms import BookForm
from models.books import all_books
from models.users import User
# from models.package import Package

booksController = Blueprint('booksController', __name__)

@booksController.route('/')
@booksController.route('/books')
def books():
    # all_packages = Package.getAllPackages()
    sorted_books = sorted(all_books, key=lambda b: b['title'].lower())
    return render_template('books.html', panel="BOOK TITLES", all_books = sorted_books)

# @package.route("/viewPackageDetail/<hotel_name>")
# def viewPackageDetail(hotel_name):
#     the_package = Package.getPackage(hotel_name=hotel_name)
#     return render_template('packageDetail.html', panel="Package Detail", package=the_package)
