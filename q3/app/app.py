from flask_login import login_required, current_user
from flask import Blueprint, render_template, request, jsonify, url_for, redirect, session, flash
from app import app, db #, login_manager

from werkzeug.security import generate_password_hash

from controllers.loanController import loanController
from controllers.auth import auth
from controllers.booksController import booksController

from models.users import User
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

    if request.method == "POST":
        author_action = request.form.get('action')
        if author_action:
            selected_genres = request.form.getlist("genres[]") #Grab all selected values
            form_data = request.form.to_dict()
            form_data["genres[]"] = selected_genres # replace key values as to_dict flattens all values

            current_count = int(request.form.get('author_count'))

            if author_action == 'add':
                current_count += 1
            elif author_action == 'remove':
                if current_count > MIN_AUTH:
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

# @app.route("/update_authors", methods=["GET"])
# @login_required
# def update_authors():
#     """
#     Handles the POST requests from the small 'Add' and 'Remove' forms.
#     Updates the author count in the session and redirects to force a re-render.
#     """
#     action = session['author_action']
#     current_count = session.get('author_count', 5)
    
#     print(action, current_count)

#     if action == 'add':
#         session['author_count'] = current_count + 1
#     elif action == 'remove':
#         if current_count > 5:
#             session['author_count'] = current_count - 1

#     return redirect(url_for('upload_book'))