from flask import Flask, render_template, url_for, redirect, flash, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, LoginManager, login_user, login_required, logout_user, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length, ValidationError, Optional
from flask_bcrypt import Bcrypt


app = Flask(__name__)

@app.route('/')
def index():
    return render_template('login.html')

@app.route('/locator')
def storeselector():
    return render_template('storeselector.html')

# User Authentication from here onwards 

db = SQLAlchemy()
DB_NAME = "database.db"

def create_app():              
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'hjshjhdjah kjshkjdhjs'
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_NAME}'
    db.init_app(app)
    
    with app.app_context():
        db.create_all()

    return app

app = create_app()
Bcrypt = Bcrypt(app)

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

class Userprofile(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), nullable = False, unique=True)
    address = db.Column(db.String(100), nullable = False, unique=False)
    phoneno = db.Column(db.String(100), nullable = False, unique=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique = True)
    


class signupForm(FlaskForm):
    email = StringField('Email', validators=[InputRequired(), Length(min=4, max=100)], render_kw={"placeholder": "Email"})
    password = PasswordField('Password', validators=[InputRequired(), Length(min=4, max=100)], render_kw={"placeholder": "Password"})
    submit = SubmitField('Sign Up')

        
class loginForm(FlaskForm):
    email = StringField('Email', validators=[InputRequired(), Length(min=4, max=100)], render_kw={"placeholder": "Email"})
    password = PasswordField('Password', validators=[InputRequired(), Length(min=4, max=100)], render_kw={"placeholder": "Password"})
    submit = SubmitField('Login')


@app.route('/')
def home():
    return render_template('home.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = loginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and Bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'error')
    return render_template('login.html', form=form)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/index', methods=['GET', 'POST'])
@login_required
def index():
    return render_template('index.html')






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





# End of User Authentication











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





if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        app.run(debug=True) 
    