from flask import Flask, render_template, session, request, redirect, flash, url_for
#from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, LoginManager, login_user, login_required, logout_user, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length, ValidationError, Optional, Email, DataRequired, EqualTo
from flask_bcrypt import Bcrypt
from models import db, CartItem
from cart import cart_bp
from datetime import datetime
from flask_mail import Mail, Message
import secrets


app = Flask(__name__)
Bcrypt = Bcrypt(app)

# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///stocks.db' ## no point doing it if ur literally over-writing in the next line cuh
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SECRET_KEY'] = 'hantulinglingerwushan'


app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587  # Use the appropriate port for your mail server
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'joewongla123@gmail.com'
app.config['MAIL_PASSWORD'] = 'eeip tzxz ddau yerb'
app.config['MAIL_DEBUG'] = True
app.config['MAIL_SUPPRESS_SEND'] = False
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_DEFAULT_SENDER'] = 'joewongla123@gmail.com'



mail = Mail(app)
db.init_app(app)


#====================================================================================================================Start of Michelle===================================================================================================
#with medric's Todo model
class Todo(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    item = db.Column(db.String(200), nullable = True)
    stock_number = db.Column(db.String(200), nullable = True)
    expiry = db.Column(db.DateTime, nullable = True) 
    description = db.Column(db.String(200), nullable = True)
    price = db.Column(db.Integer, nullable = True)
    date_created = db.Column(db.DateTime, default = datetime.utcnow)   
    picture = db.Column(db.String(200), nullable = True)
 

    def __repr__(self):
        return f"<Task %r{self.id}>"

@app.route('/')
def home():
    return render_template('home.html')


@app.route('/index', methods=['GET', 'POST'])
@login_required
def index():
    return render_template('index.html')

@app.route('/customer', methods=['GET', 'POST'])
@login_required
def customer_interface():
    if 'cart_session_id' not in session:
        session['cart_session_id'] = datetime.now().strftime('%Y%m%d%H%M%S%f')

    if request.method == 'POST':
        product_id = request.form.get('product_id')
        requested_quantity = int(request.form.get('quantity', 1))

        product = Todo.query.get(product_id)
        if product:
            available_quantity = product.stock_number  
            if requested_quantity <= int(available_quantity):
                cart_item = CartItem.query.filter_by(product_id=product_id, session_id=session['cart_session_id']).first()

                if cart_item:
                    cart_item.quantity += requested_quantity
                else:
                    cart_item = CartItem(product_id=product_id, quantity=requested_quantity, session_id=session['cart_session_id'])
                    db.session.add(cart_item)

                db.session.commit()
            else:
                flash('Error: Requested quantity exceeds available stock.')

    products = Todo.query.all()

    return render_template('customer.html', products=products)

app.register_blueprint(cart_bp)
#====================================================================================================================End of Michelle===================================================================================================






#====================================================================================================================Start of Medric===================================================================================================
@app.route('/stock', methods=['POST', 'GET'])
@login_required
def Stockpage():
    db.create_all()
    
    # Clean up expired stocks
    expired_stocks = Todo.query.filter(Todo.expiry < datetime.today().date()).all()
    for stock in expired_stocks:
        db.session.delete(stock)
    db.session.commit()
    
    if request.method == "POST":
        content1 = request.form['item']
        content2 = request.form['stock_number']
        content3 = request.form['expiry']
        content4 = request.form['price']
        content5 = request.form['description']
        content6 = request.form['picture']

        expiry_date = datetime.strptime(content3, "%Y-%m-%d").date()
        if expiry_date < datetime.today().date():
            flash('The stock is expired. Please enter a valid expiry date.', 'error')
            return redirect('/stock')

        new_task = Todo(item=content1, stock_number=content2, expiry=expiry_date, price=content4, description=content5, picture=content6)

        try:
            db.session.add(new_task)
            db.session.commit()
            flash('New stock added successfully.', 'success')
            return redirect('/stock')
        except:
            return "There was an issue adding your stock"
    else:
        stocks = Todo.query.order_by(Todo.date_created).all()
        return render_template('stockpage.html', stocks=stocks)
@app.route('/delete/<int:id>')
def delete(id):
    stock_delete = Todo.query.get(id)

    if stock_delete:
        cart_items = CartItem.query.filter_by(product_id=id).all()

        for item in cart_items:
            db.session.delete(item)

        try:
            db.session.delete(stock_delete)
            db.session.commit()
            flash('Stock Deleted successfully.', 'success')
            return redirect('/stock')
        except:
            db.session.rollback()
            return "There was a problem deleting your stock"
    else:
        return "Stock item not found"
@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update(id):
    stock = Todo.query.get(id)

    if request.method == 'POST':
        stock.item = request.form['item']
        stock.stock_number = request.form['stock_number']
        stock.expiry = datetime.strptime(request.form['expiry'], "%Y-%m-%d").date()
        stock.price = request.form['price']
        stock.description = request.form['description']
        stock.picture = request.form['picture']

        try:
            db.session.commit()
            return redirect('/stock')
        except:
            return "There was an error updating your stock"
    else:
        return render_template('update.html', stock=stock)
#====================================================================================================================End of Medric===================================================================================================
    








#====================================================================================================================Start of ZY===================================================================================================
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

@app.route('/checkout')
@login_required
def checkout():
    cart_session_id = session.get('cart_session_id')
    
    if cart_session_id:
        cart_items = CartItem.query.filter_by(session_id=cart_session_id).all()
        
        if cart_items:
            return render_template("checkout.html")
        else:
            flash('Your cart is empty. Please add items before checking out.', 'error')
            return redirect(url_for('customer_interface'))
    else:
        flash('Your cart is empty. Please add items before checking out.', 'error')
        return redirect(url_for('customer_interface'))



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
        session_id = session.get('cart_session_id')
        cart_items = CartItem.query.filter_by(session_id=session_id).all()
        for cart_item in cart_items:
            product = Todo.query.get(cart_item.product_id)
            if product:
                try:
                    current_quantity = int(product.stock_number)
                    new_quantity = max(current_quantity - cart_item.quantity, 0)
                    product.stock_number = str(new_quantity)
                except ValueError:
                    flash(f'Error updating stock for product ID {product.id}. Invalid stock number.', 'error')
        try:
            db.session.commit()
            for cart_item in cart_items:
                db.session.delete(cart_item)
            db.session.commit()
            flash('Checkout successful! Inventory updated.', 'success')
            return redirect(url_for('confirmation'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred during checkout. Please try again.', 'error')
            print(f"Checkout error: {e}")        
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
    session_id = session.get('cart_session_id')
    cart_items = CartItem.query.filter_by(session_id=session_id).all()
    for cart_item in cart_items:
        product = Todo.query.get(cart_item.product_id)
        if product:
            try:
                current_quantity = int(product.stock_number)
                new_quantity = max(current_quantity - cart_item.quantity, 0)
                product.stock_number = str(new_quantity)
            except ValueError:
                flash(f'Error updating stock for product ID {product.id}. Invalid stock number.', 'error')    
    return render_template('orders.html', orders=orders)

@app.route('/edit_order/<int:order_id>', methods=['GET', 'POST'])
def edit_order(order_id):
    order = CheckoutData.query.get_or_404(order_id)

    if request.method == 'POST':
        # Update order with new data
        order.full_name = request.form['full_name']
        order.email = request.form['email']
        order.address = request.form['address']
        order.city = request.form['city']
        order.state = request.form['state']
        order.zip_code = request.form['zip_code']
        order.card_name = request.form['card_name']
        order.card_number = request.form['card_number']
        order.expiry_month = request.form['expiry_month']
        order.expiry_year = request.form['expiry_year']


        # Check if 'cvv' is present in the form
        if 'cvv' in request.form:
            order.cvv = request.form['cvv']

        # Commit the changes to the database
        db.session.commit()

        return redirect(url_for('view_orders'))

    return render_template('edit_order.html', order=order)


@app.route('/delete_order/<int:order_id>', methods=['GET', 'POST'])
def delete_order(order_id):
    order = CheckoutData.query.get_or_404(order_id)

    if request.method == 'POST':
        # Delete the order
        db.session.delete(order)
        db.session.commit()
        return redirect(url_for('view_orders'))

    return render_template('delete_order.html', order=order)
#====================================================================================================================End of ZY===================================================================================================




#====================================================================================================================Start of JOE===================================================================================================

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), nullable = False, unique=True)
    password = db.Column(db.String(100), nullable=False)
    profile = db.relationship('Userprofile', backref='user', lazy=True)
    reset_token = db.Column(db.String(100), nullable=True)

    def get_reset_token(self):
        token = secrets.token_urlsafe(32)
        self.reset_token = token
        db.session.commit()
        return token

    @staticmethod
    def verify_reset_token(token):
        user = User.query.filter_by(reset_token=token).first()
        return user
    

class Userprofile(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), nullable = False, unique=True)
    address = db.Column(db.String(100), nullable = False, unique=False)
    phoneno = db.Column(db.String(100), nullable = False, unique=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique = True)
    


class signupForm(FlaskForm):
    email = StringField('Email', validators=[InputRequired(), Email(), Length(min=4, max=100)], render_kw={"placeholder": "Email"})
    password = PasswordField('Password', validators=[InputRequired(), Length(min=4, max=100)], render_kw={"placeholder": "Password"})
    submit = SubmitField('Sign Up')

        
class loginForm(FlaskForm):
    email = StringField('Email', validators=[InputRequired(), Length(min=4, max=100)], render_kw={"placeholder": "Email"})
    password = PasswordField('Password', validators=[InputRequired(), Length(min=4, max=100)], render_kw={"placeholder": "Password"})
    submit = SubmitField('Login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = loginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and Bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user)
            if user.email.endswith('@mns.co.com'):
                # Redirect to staff dashboard
                return redirect(url_for('Stockpage'))
            else:
                # Redirect to customer dashboard
                return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'error')
    return render_template('login.html', form=form)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user_id = current_user.id
    user_profile = Userprofile.query.filter_by(user_id=user_id).first()
    print(f"Current User ID: {current_user.id}")
    print(f"User Profile: {user_profile}")

    return render_template('profile.html', user_profile=user_profile)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    form = signupForm()
    if request.method == 'POST':
        if not form.validate_on_submit():
            flash('Invalid email or password', 'error')
            return redirect(url_for('signup'))
            
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if not user:
            hashed_password = Bcrypt.generate_password_hash(form.password.data)
            new_user = User(email=form.email.data, password=hashed_password)
            db.session.add(new_user)
            db.session.commit()


            user_id = new_user.id
            new_userprofile = Userprofile(email=form.email.data, address="", phoneno= "",user_id=user_id )
            db.session.add(new_userprofile)
            db.session.commit()
            return redirect(url_for('login'))
        
        else:
            flash('Email address already exists', 'error')
            return redirect(url_for('signup'))


        

    return render_template('signup.html', form=form)

class UpdateProfileForm(FlaskForm):
    address = StringField('Address', validators=[Optional(), Length(max=100)], render_kw={"placeholder": "Enter Postal Code"})
    phoneno = StringField('Phone Number', validators=[Optional(), Length(max=100)], render_kw={"placeholder": "Phone Number"})
    submit = SubmitField('Update Profile')

@app.route('/update_profile', methods=['GET', 'POST'])
@login_required
def update_profile():
    form = UpdateProfileForm()

    if form.validate_on_submit():
        user_id = current_user.id
        user_profile = Userprofile.query.filter_by(user_id=user_id).first()

        if user_profile:
            # Update the user profile with the form data
            user_profile.address = form.address.data
            user_profile.phoneno = form.phoneno.data

            # Commit changes to the database
            db.session.commit()

            return redirect(url_for('profile'))

    return render_template('update_profile.html', form=form)

@app.route('/confirm_delete_account', methods=['GET', 'POST'])
@login_required
def confirm_delete_account():
    if request.method == 'POST':
        # If the user confirms the deletion, delete the account
        user_id = current_user.id
        user = Userprofile.query.get(user_id)

        if user:
            # Delete the user and associated profile
            db.session.delete(user)
            db.session.commit()
            user = User.query.get(user_id)
            db.session.delete(user)
            db.session.commit()

            
            return redirect(url_for('account_deleted'))

    return render_template('confirm_delete_account.html')


@app.route('/account_deleted', methods=['GET', 'POST'])
def account_deleted():
    if request.method == 'POST':
        return redirect(url_for('account_deleted'))
    return render_template('account_deleted.html')

def generate_reset_token():
    reset_token = secrets.token_urlsafe(32)
    print(f"Generated reset token: {reset_token}")

    user = User.query.filter_by(email=User.email)
    user.reset_token = reset_token
    db.session.commit()

    return reset_token

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()

        if user:
            reset_token = generate_reset_token()
            print(f"Reset Token: {reset_token}")  # Add this line to print the token
            user.reset_token = reset_token
            db.session.commit()

            send_password_reset_email(user.email, reset_token)

            flash('An email with instructions to reset your password has been sent.', 'info')
            return redirect(url_for('login'))
        elif not user:
            flash('No account found with that email address.', 'error')
            return redirect(url_for('login'))
    return render_template('forgot_password.html')

class ResetPasswordForm(FlaskForm):
    new_password = PasswordField('New Password', validators=[InputRequired(), Length(min=4, max=100)])
    confirm_password = PasswordField('Confirm New Password', validators=[InputRequired(), EqualTo('new_password', message='Passwords must match')])
    submit = SubmitField('Reset Password')


@app.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    print(f"Entered reset_password with token: {token}")
    user = User.verify_reset_token(token)
    form = ResetPasswordForm()

    if user is None:
        flash('Invalid or expired token.', 'error')
        print(f"Verified user: {user}")
        return redirect(url_for('forgot_password'))
    
    if form.validate_on_submit():
            print("form validate")
            new_password = request.form.get('new_password')
            hashed_password = Bcrypt.generate_password_hash(new_password).decode('utf-8')

            # Update the user's password and reset the token
            user.password = hashed_password
            user.reset_token = None
            db.session.commit()

            flash('Your password has been updated. You can now log in.', 'success')
            return redirect(url_for('login'))  # Redirect to the login page instead\
    else:
        print("form not validate")
        return render_template('reset_password.html', form=form)




def send_password_reset_email(email, token):
    reset_url = url_for('reset_password', token=token, _external=True)
    msg = Message('Password Reset Request', sender='joewongla123@gmail.com', recipients=[email])
    msg.body = f'''To reset your password, click the following link:
    {reset_url}

    If you did not make this request, please ignore this email.
    '''
    mail.send(msg)
#====================================================================================================================End of JOE===================================================================================================

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    ## Boot pre-processing
    app.run(host="0.0.0.0", port=8000,debug=True)