from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expenses.db'
db = SQLAlchemy(app)



class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True)


class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"))
    note = db.Column(db.String(200))


@app.route("/")
def home():
    categories = Category.query.all()
    expenses = Expense.query.order_by(Expense.date.desc()).all()
    return render_template("index.html", categories=categories, expenses=expenses)

@app.route("/add-category", methods=["POST"])
def add_category():
    name = request.form.get("name").strip()
    if name:
        db.session.add(Category(name=name))
        db.session.commit()
    return redirect("/")

@app.route("/add-expense", methods=["POST"])
def add_expense():
    try:
        amount = float(request.form.get("amount"))
        date = datetime.strptime(request.form.get("date"), "%Y-%m-%d").date()
        category_id = int(request.form.get("category_id"))
        note = request.form.get("note")

        expense = Expense(amount=amount, date=date, category_id=category_id, note=note)
        db.session.add(expense)
        db.session.commit()
    except:
        pass  

    return redirect("/")

@app.route("/report")
def report():
   
    from sqlalchemy import extract, func

    results = (
        db.session.query(
            extract("year", Expense.date).label("year"),
            extract("month", Expense.date).label("month"),
            func.sum(Expense.amount).label("total")
        )
        .group_by("year", "month")
        .all()
    )

    return render_template("report.html", results=results)

@app.route("/delete-expense/<int:id>")
def delete_expense(id):
    expense = Expense.query.get(id)
    if expense:
        db.session.delete(expense)
        db.session.commit()
    return redirect("/")



if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
