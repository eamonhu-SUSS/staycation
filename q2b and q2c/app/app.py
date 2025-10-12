from flask_login import login_required, current_user
from flask import Blueprint, render_template, request, jsonify, url_for, redirect
from app import app, db #, login_manager

from werkzeug.security import generate_password_hash

# Register Blueprint so we can factor routes
from controllers.auth import auth
from controllers.booksController import booksController

from models.users import User
from models.forms import BookForm

# register blueprint from respective module
app.register_blueprint(auth)
app.register_blueprint(booksController)

@app.route('/base')
def show_base():
    return render_template('base.html')