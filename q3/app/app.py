# https://medium.com/@dmitryrastorguev/basic-user-authentication-login-for-flask-using-mongoengine-and-wtforms-922e64ef87fe

from flask_login import login_required, current_user
from flask import Blueprint, render_template, request, jsonify, url_for, redirect, session, flash
from app import app, db #, login_manager

from werkzeug.security import generate_password_hash

# Register Blueprint so we can factor routes
# from bmi import bmi, get_dict_from_csv, insert_reading_data_into_database

from controllers.loanController import loanController
from controllers.auth import auth
from controllers.bookController import booking
from controllers.booksController import booksController

from models.package import Package
# from models.book import Booking
from models.users import User
from models.forms import BookForm
from models.book import Book

#for uploading file
import csv
import io
import json
import datetime as dt
import os

# register blueprint from respective module
app.register_blueprint(loanController)
app.register_blueprint(auth)
app.register_blueprint(booksController)

# @app.template_filter('formatdate') # use this name
# def format_date(value, format="%#d/%m/%Y"):
#     """Format a date time to (Default): dd/mm/YYYY"""
#     if value is None:
#         return ""
#     return value.strftime(format)

# @app.template_filter('formatmoney') # use this name
# def format_money(value, ndigits=2):
#     """Format money with 2 decimal digits"""
#     if value is None:
#         return ""
#     return f'{value:.{ndigits}f}'

@app.route('/base')
def show_base():
    return render_template('base.html')

@app.route("/uploadBook", methods=["POST", "GET"])
@login_required
def upload_book():
    MIN_AUTH = 1
    genres = [
        "Animals", "Business", "Comics", "Communication", "Dark Academia", 
        "Emotion", "Fantasy", "Fiction", "Friendship", "Graphic Novels", "Grief", 
        "Historical Fiction", "Indigenous", "Inspirational", "Magic", "Mental Health", 
        "Nonfiction", "Personal Development",  "Philosophy", "Picture Books", "Poetry", 
        "Productivity", "Psychology", "Romance", "School", "Self Help"
        ]

    # if 'author_count' not in session:
    # # Default starting value matches the |default(5) in the HTML template
    #     session['author_count'] = 5

    if request.method == "POST":
        author_action = request.form.get('action')
        if author_action:
            selected_genres = request.form.getlist("genres[]") #Grab all selected values
            form_data = request.form.to_dict()
            form_data["genres[]"] = selected_genres # replace key values as to_dict flattens all values
            # print(form_data)
            # session['form_data'] = form_data  # persist entered data
            # current_count = session.get('author_count', 5)
            current_count = int(request.form.get('author_count'))

            # print(author_action, current_count)

            if author_action == 'add':
                #session['author_count'] = current_count + 1
                current_count += 1
            elif author_action == 'remove':
                if current_count > MIN_AUTH:
                    #session['author_count'] = current_count - 1
                    current_count -= 1
            return render_template('uploadBook.html', panel="ADD A BOOK", genres=genres, form_data=form_data, current_author_count = current_count, min_auth=MIN_AUTH)

        else:
            selected_genres = request.form.getlist('genres[]') # Grab list of genres
            form_dict = request.form.to_dict()

            # Check if authors are also Illustrators
            authors = []
            i = 1
            while True:
                author_name = form_dict.get(f"author_{i}")
                if not author_name:  # stop when no more authors
                    break

                # Check if this author is also an illustrator
                if form_dict.get(f"illustrator_{i}") == "True":
                    author_name += " (Illustrator)"
                    form_dict.pop(f"illustrator_{i}")

                authors.append(author_name.strip())
                form_dict.pop(f"author_{i}")
                i += 1

            # Preparing dictionary for entry into MongoDB database
            title = form_dict.get('title')
            form_dict.pop('title'); form_dict.pop('author_count'); form_dict.pop('genres[]') # Pop all fields not necessary
            form_dict['genres'] = selected_genres
            description = form_dict['description'].splitlines()
            description = [line for line in form_dict['description'].splitlines() if line.strip()] # Remove empty strings in the list
            form_dict['description'] = description
            form_dict['available'] = form_dict['copies']
            book_result = Book.create_book(title=title, authors=authors, **form_dict)

            if book_result is None:
                flash("Book creation failed: book with this title already exists.", "danger")
            else:
                flash("Book submitted successfully!", "success")

            return redirect(url_for('upload_book'))

    if request.method == "GET":
        return render_template('uploadBook.html', panel="ADD A BOOK", genres=genres, form_data={}, min_auth = MIN_AUTH)

@app.route("/update_authors", methods=["GET"])
@login_required
def update_authors():
    """
    Handles the POST requests from the small 'Add' and 'Remove' forms.
    Updates the author count in the session and redirects to force a re-render.
    """
    action = session['author_action']
    current_count = session.get('author_count', 5)
    
    print(action, current_count)

    if action == 'add':
        session['author_count'] = current_count + 1
    elif action == 'remove':
        if current_count > 5:
            session['author_count'] = current_count - 1
    

    # CRITICAL: Redirect back to the form route. This forces Flask to re-run 
    # the main route, fetch the *new* session count, and re-render the HTML.
    return redirect(url_for('upload_book'))


# @app.route("/upload", methods=['GET','POST'])
# @login_required
# def upload():
#     if request.method == 'GET':
#         return render_template("upload.html", name=current_user.name, panel="Upload")
#     elif request.method == 'POST':
#         type = request.form.get('type')
#         if type == 'create':
#             print("No create Action yet")
#         elif type == 'upload':
#             file = request.files.get('file')
#             datatype = request.form.get('datatype')

#             data = file.read().decode('utf-8')
#             dict_reader = csv.DictReader(io.StringIO(data), delimiter=',', quotechar='"')
#             file.close()

#             if datatype == "Users":
#                 for item in list(dict_reader):
#                     pwd = generate_password_hash(item['password'], method='sha256')
#                     User.createUser(email=item['email'], password=pwd, name=item['name'])
#             elif datatype == "Package":
#                 for item in list(dict_reader):
#                     Package.createPackage(hotel_name=item['hotel_name'], duration=int(item['duration']),
#                         unit_cost=float(item['unit_cost']), image_url=item['image_url'],
#                         description=item['description'])
#             elif datatype == "Booking":
#                 for item in list(dict_reader):
#                     existing_user = User.getUser(email=item['customer'])
#                     existing_package = Package.getPackage(hotel_name=item['hotel_name'])
#                     check_in_date=dt.datetime.strptime(item['check_in_date'], "%Y-%m-%d")

#                     aBooking = Booking.createBooking(check_in_date=check_in_date, customer=existing_user, package=existing_package)
#                     aBooking.calculate_total_cost()
                    
#         return render_template("upload.html", panel="Upload")
    
@app.route("/changeAvatar")
def changeAvatar():
    basedir = os.path.abspath(os.path.dirname(__file__))
    # Specify the relative path to the subfolder
    subfolder_path = os.path.join('assets', 'img/avatar')
    # Join the base directory with the subfolder path
    subfolder_abs_path = os.path.join(basedir, subfolder_path)
    
    files = []
    for filename in os.listdir(subfolder_abs_path):
        path = os.path.join(subfolder_abs_path, filename)
        if os.path.isfile(path):
            files.append(filename)
            # url_for('static') /static/default.jpg etc
    return render_template("changeAvatar.html", filenames=files, panel="Change Avatar") 

@app.route("/chooseAvatar", methods=['POST'])
def chooseAvatar():
    # get the filename
    chosenPath = request.json['path']
    print('chosen path: ', chosenPath)
  
    basedir = os.path.abspath(os.path.dirname(__file__))

    # Specify the relative path to the subfolder
    subfolder_path = os.path.join('assets', 'img/avatar')

    # Join the base directory with the subfolder path
    subfolder_abs_path = os.path.join(basedir, subfolder_path)
    
    filename = chosenPath.split('/')[-1]
    User.addAvatar(current_user, filename)
    
    return jsonify(path=chosenPath)

  