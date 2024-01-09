from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy



app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
db = SQLAlchemy(app)

class CheckoutData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(50), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    zip_code = db.Column(db.String(10), nullable=False)
    card_name = db.Column(db.String(100), nullable=False)
    card_number = db.Column(db.String(16), nullable=False)
    expiry_month = db.Column(db.String(20), nullable=False)
    expiry_year = db.Column(db.Integer, nullable=False)
    cvv = db.Column(db.String(4), nullable=False)


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/locator')
def storeselector():
    return render_template('storeselector.html')

@app.route('/process_checkout', methods=['GET', 'POST'])
def process_checkout():
    if request.method == 'POST':
        # Get form data
        full_name = request.form['full_name']
        email = request.form['email']
        address = request.form['address']
        city = request.form['city']
        state = request.form['state']
        zip_code = request.form['zip_code']
        card_name = request.form['card_name']
        card_number = request.form['card_number']
        expiry_month = request.form['expiry_month']
        expiry_year = request.form['expiry_year']
        cvv = request.form['cvv']

        # Create a CheckoutData instance
        checkout_data = CheckoutData(
            full_name=full_name,
            email=email,
            address=address,
            city=city,
            state=state,
            zip_code=zip_code,
            card_name=card_name,
            card_number=card_number,
            expiry_month=expiry_month,
            expiry_year=expiry_year,
            cvv=cvv
        )

        # Add the instance to the database and commit
        db.session.add(checkout_data)
        db.session.commit()

        return render_template('confirmation.html', order=checkout_data, success='Checkout successful!')

    return render_template('checkout.html', error='Form submission failed.')

@app.route('/confirmation/<int:order_id>')
def confirmation(order_id):
    # Fetch the order details from the database based on the order_id
    order = CheckoutData.query.get_or_404(order_id)
    return render_template('confirmation.html', order=order)

@app.route('/orders')
def view_orders():
    # Query all orders from the database
    orders = CheckoutData.query.all()
    return render_template('orders.html', orders=orders)


if __name__ == "__main__":
    with app.app_context():         # <--- without these two lines, 
        db.create_all()             # <--- we get the OperationalError in the title
        app.run(debug=True)
