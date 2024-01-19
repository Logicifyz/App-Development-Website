from flask import Flask, render_template, session, request, redirect, flash
from flask_sqlalchemy import SQLAlchemy
from models import db, CartItem
from cart import cart_bp
from datetime import datetime



app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///stocks.db' 
app.config['SECRET_KEY'] = 'afjkkll'
db.init_app(app)  

class Todo(db.Model):
    id = db.Column(db.Integer, primary_key = True)
    item = db.Column(db.String(200), nullable = False)
    stock_number = db.Column(db.String(200), nullable = False)
    expiry = db.Column(db.DateTime, nullable = False) 
    description = db.Column(db.String(200), nullable = False)
    price = db.Column(db.Integer, nullable = False)
    date_created = db.Column(db.DateTime, default = datetime.utcnow)    

    def __repr__(self):
        return f"<Task %r{self.id}>"

with app.app_context():
    db.drop_all()
    db.create_all()

    products = Todo.query.all()

    for product in products:
    
        product = Todo(
            item=product.item,
            description=product.description,
            price=product.price,
            stock_number=product.stock_number,
        )
        db.session.add(product)

    db.session.commit()


@app.route('/') 
def index():
    return render_template('index.html')

@app.route('/locator')
def storeselector():
    return render_template('storeselector.html')

@app.route('/customer', methods=['GET', 'POST'])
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


@app.route('/stock', methods=['POST', 'GET'])
def Stockpage():
    db.create_all()
    if request.method == "POST":
        content1 = request.form['item']
        content2 = request.form['stock_number']
        content3 = request.form['expiry']
        content4 = request.form['price']
        content5 = request.form['description']
        expiry_date = datetime.strptime(content3, "%Y-%m-%d").date()
        new_task = Todo(item=content1, stock_number=content2, expiry=expiry_date, price=content4, description=content5)

        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect('/stock')
        except:
            return "There was an issue adding your stock"
    else:
        stocks = Todo.query.order_by(Todo.date_created).all()
        return render_template('stockpage.html', stocks=stocks)
@app.route('/delete/<int:id>')
def delete(id):
    stock_delete = Todo.query.get(id)

    try:
        db.session.delete(stock_delete)
        db.session.commit()
        return redirect('/stock')
    except:
        return "There was a problem deleting your stock"
@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update(id):
    stock = Todo.query.get(id)

    if request.method == 'POST':
        stock.item = request.form['item']
        stock.stock_number = request.form['stock_number']
        stock.expiry = datetime.strptime(request.form['expiry'], "%Y-%m-%d").date()
        stock.price = request.form['price']
        stock.description = request.form['description']

        try:
            db.session.commit()
            return redirect('/stock')
        except:
            return "There was an error updating your stock"
    else:
        return render_template('update.html', stock=stock)

if __name__ == "__main__":
    app.run(debug=True)



