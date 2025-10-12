from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime, timedelta, date
from app import db


loanController = Blueprint('loanController', __name__)

@loanController.route('/loans', methods=['GET', 'POST'])
@login_required
def loans():
      if request.method == "GET":
        return render_template('loan.html', panel="CURRENT LOANS")

