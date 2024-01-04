from flask import Flask, render_template, url_for, request, redirect

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/locator')
def storeselector():
    return render_template('storeselector.html')

if __name__ == "__main__":
    app.run(debug=True)

# User Authentication from here onwards
    
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        # Implement user registration logic here
        # You can access form data using request.form['fieldname']
        # Example: username = request.form['username']
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Implement user login logic here
        # You can access form data using request.form['fieldname']
        # Example: entered_username = request.form['username']
        return redirect(url_for('account'))
    return render_template('login.html')

@app.route('/account')
def account():
    # Implement logic to fetch and display user account information
    return render_template('account.html')

if __name__ == '__main__':
    app.run(debug=True)


# End of User Authentication