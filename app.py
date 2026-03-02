# imports
from flask import Flask, render_template, request
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone, timedelta
from sqlalchemy import func
from sqlalchemy.orm import Mapped

# type hint
visit_count =Mapped[int]

# App
app = Flask(__name__)


# Database Config
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///clipcount.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Customer Table
class Customer(db.Model):
    __tablename__ = "customers"

    id = db.Column(db.Integer, primary_key=True)
    barber_id = db.Column(db.Integer)

    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100))
    phone_no = db.Column(db.String(20))

    visit_count = db.Column(db.Integer, default=0)
    cycle_start_date = db.Column(db.DateTime, default=datetime.utcnow)
    last_visit_date = db.Column(db.DateTime)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __init__(self, first_name, last_name=None, phone_no=None, visit_count=0, cycle_start_date=None, last_visit_date=None):
        self.first_name = first_name
        self.last_name = last_name
        self.phone_no = phone_no
        self.visit_count = visit_count
        self.cycle_start_date = cycle_start_date or datetime.utcnow()
        self.last_visit_date = last_visit_date


# Routes

@app.route("/")
def index():
    total_customers = Customer.query.count()

    total_visits = db.session.query(func.sum(Customer.visit_count)).scalar() or 0

    first_of_month = datetime.now(timezone.utc).replace(day=1, hour=0, second=0, microsecond=0)
    monthly_visits = Customer.query.filter(Customer.last_visit_date != None, Customer.last_visit_date >= first_of_month).count()

    near_rewards = Customer.query.filter(Customer.visit_count.in_([4, 9])).count()
    latest_customers = Customer.query.order_by(Customer.created_at.desc()).limit(5).all()

    stats = {
        "total_customers": total_customers,
        "total_visits": total_visits,
        "monthly_visits": monthly_visits,
        "near_rewards": near_rewards,
        "latest_customers": latest_customers
    }
    return render_template("dashboard.html", stats=stats, latest_customers=latest_customers)

@app.route("/view_all")
def view_all():
    customers = Customer.query.all()
    return render_template("view_all.html", customers=customers)

@app.route("/customer_profile/<int:customer_id>")
def customer_profile(customer_id):

    return render_template('customer_profile.html')

@app.route("/add_customer", methods=["GET", "POST"])
def add_customer():
    if request.method == "POST":
        first_name = request.form.get("first_name")
        last_name = request.form.get("last_name")
        phone_no = request.form.get("phone_no")

        # Create New Customer Object
        new_customer = Customer(
            first_name=first_name,
            last_name=last_name,
            phone_no=phone_no,
            visit_count=0,
            cycle_start_date=datetime.utcnow(),
            last_visit_date=None
        )

        # Add to DB
        db.session.add(new_customer)
        db.session.commit()

        return f"Customer {first_name} {last_name} added!"

    return render_template("addcustomer.html")




# Run
if __name__ == "__main__":
    with app.app_context():
        db.create_all()   
    app.run(debug=True, port=5000)


