from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta

app = Flask(__name__, template_folder = 'website/template', static_folder = 'website/static')
app.secret_key = "fintech"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    firstName = db.Column(db.String(20), nullable = False)
    lastName = db.Column(db.String(20), nullable = False)
    email = db.Column(db.String(100), nullable = False)
    password = db.Column(db.String(20), nullable = False)

class Account(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    bank = db.Column(db.String(20), nullable = False)
    accountNumber = db.Column(db.String(20), nullable = False)
    cardType = db.Column(db.String(10), nullable = False)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key =  True)
    title = db.Column(db.String(20), nullable = False)
    amount = db.Column(db.Float, nullable = False)
    category = db.Column(db.String(20))
    date = db.Column(db.DateTime, default = datetime.utcnow)
    user_id = db.Column(db.Integer)
    
with app.app_context():
    db.create_all()


@app.route("/login", methods = ["POST", "GET"])
def login():
    if request.method == "POST":
        email = request.form.get('email')
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()

        if user and user.password == password:
            session["user_id"] = user.id
            return redirect(url_for("dashboard"))
        else:
            return "invalid email or password"
        
    return render_template("login.html")

@app.route("/createaccount", methods = ["POST", "GET"])
def createaccount():

    if request.method == "POST":
        firstName = request.form.get("firstName")
        lastName = request.form.get("lastName")
        email = request.form.get("email")
        password = request.form.get("password")

        new_user = User(
            firstName = firstName,
            lastName = lastName,
            email = email,
            password = password
        )

        db.session.add(new_user)
        db.session.commit()

        session["user_id"] = new_user.id

        return redirect(url_for("create"))
    
    return render_template("createaccount.html")

@app.route("/create", methods = ["POST", "GET"])
def create():

    if "user_id" not in session:
        return redirect(url_for("createaccount"))

    if request.method == "POST":
        bank = request.form.get("bank")
        accountNumber = request.form.get("accountNumber")
        cardType = request.form.get("cardType")

        detail = Account(
            bank = bank,
            accountNumber = accountNumber,
            cardType = cardType,
            user_id = session["user_id"]
        )

        db.session.add(detail)
        db.session.commit()

        return redirect(url_for("login"))
    
    return render_template("create.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])

    if request.method == "POST":
        title = request.form.get("title")
        amount = request.form.get("amount")
        category = request.form.get("category")

        if not title or not amount or not category:
            return "All fields are required", 400

        try:
            new_transaction = Transaction(
                title=title,
                amount=float(amount),
                category=category,
                user_id=session["user_id"]
            )

            db.session.add(new_transaction)
            db.session.commit()

        except Exception as e:
            print(f"ERROR: {e}")
            return f"ERROR: {e}"

        return redirect(url_for("dashboard"))

    transactions = Transaction.query.filter_by(
        user_id=session["user_id"]
    ).order_by(Transaction.id.desc()).all()

    categories = {}
    spending_by_date = {}
    profit_loss = {"profit": 0, "loss": 0}

    for t in transactions:

        # --- PROFIT / LOSS CLASSIFICATION ---
        income_categories = ["salary", "allowance"]

        if t.category.lower() in income_categories:
            tx_type = "profit"
        else:
            tx_type = "loss"

        # accumulate profit/loss totals
        profit_loss[tx_type] += t.amount

        # --- CATEGORY DATA (unchanged) ---
        if t.category in categories:
            categories[t.category] += t.amount
        else:
            categories[t.category] = t.amount

        # --- DATE DATA (unchanged) ---
        date_str = t.date.strftime("%Y-%m-%d")
        if date_str in spending_by_date:
            spending_by_date[date_str] += t.amount
        else:
            spending_by_date[date_str] = t.amount

    most_spent_category = None

    if categories:
        most_spent_category = max(categories, key=categories.get)

    highest_spending_day = None

    if spending_by_date:
        highest_spending_day = max(spending_by_date, key=spending_by_date.get)

    if highest_spending_day:
        highest_spending_day = datetime.strptime(highest_spending_day, "%Y-%m-%d").strftime("%A")

    now = datetime.utcnow()
    one_week_ago = now - timedelta(days=7)
    two_weeks_ago = now - timedelta(days=14)

    this_week_total = 0
    last_week_total = 0

    for t in transactions:
        if t.date >= one_week_ago:
            this_week_total += t.amount
        elif two_weeks_ago <= t.date < one_week_ago:
            last_week_total += t.amount

    percentage_change = 0

    if last_week_total > 0:
        percentage_change = ((this_week_total - last_week_total) / last_week_total) * 100

    recent_transactions = transactions[:5]

    total_balance = sum(t.amount for t in transactions)

    profit = sum(
        t.amount for t in transactions
        if t.category.lower() in ["salary", "allowance"]
    )

    loss = sum(
        t.amount for t in transactions
        if t.category.lower() not in ["salary", "allowance"]
    )

    net = profit - loss

    return render_template(
        "dashboard.html",
        user=user,
        recent_transactions=recent_transactions,
        transactions=transactions,
        categories=categories,
        spending_by_date=spending_by_date,
        total_balance=total_balance,
        ost_spent_category=most_spent_category,
        highest_spending_day=highest_spending_day,
        percentage_change=round(percentage_change, 1),
        profit_loss=profit_loss
    )


if __name__ == "__main__":
    app.run(debug=True)