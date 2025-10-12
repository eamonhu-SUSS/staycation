from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime, timedelta, date
from app import db

from models.users import User
from models.book import Book
from models.loan import Loan

loanController = Blueprint('loanController', __name__)

@loanController.route('/loans', methods=['GET', 'POST'])
@login_required
def loans():
    if request.method == "GET":
        user = current_user.id
        loans = Loan.retrieve_all_loans(user)
        current_date = datetime.now()

        for loan in loans:
            due_date = loan.borrowDate + timedelta(weeks=2)
            is_overdue = current_date > due_date
            loan.is_overdue = is_overdue
            loan.due_date = due_date

    return render_template('loan.html', panel="CURRENT LOANS", loans=loans)

@loanController.route('/deleteLoan/<loan_id>', methods=["POST"])
@login_required
def delete_loan(loan_id):
    loan = Loan.delete_loan(loan_id)
    if loan:
        flash("Book successfully deleted!", "success")
    else:
        flash("Book deletion was unsuccessful :(", "danger")

    return redirect(url_for("loanController.loans"))

@loanController.route('/renewLoan/<loan_id>', methods=["POST"])
@login_required
def renew_loan(loan_id):
    loan = Loan.renew_loan(loan_id)
    if loan:
        flash("Book successfully renewed!", "success")
    else:
        flash("Book renewal was unsuccessful :(", "danger")

    return redirect(url_for("loanController.loans"))

@loanController.route('/returnLoan/<loan_id>', methods=["POST"])
@login_required
def return_loan(loan_id):
    loan = Loan.return_loan(loan_id)
    if loan:
        flash("Book successfully returned!", "success")
    else:
        flash("Book return was unsuccessful :(", "danger")

    return redirect(url_for("loanController.loans"))

