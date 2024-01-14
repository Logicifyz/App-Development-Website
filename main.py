from flask import Flask, render_template, session, request
from flask_sqlalchemy import SQLAlchemy
from models import db, Product, CartItem
from cart import cart_bp
from datetime import datetime



app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db' 
app.config['SECRET_KEY'] = 'afjkkll'
db.init_app(app)  


with app.app_context():
    db.drop_all()
    db.create_all()
    if db.session.query(Product).count() == 0:
        product1 = Product(item='Product 1', description='Description for Product 1', price=19.99, stock_number='10', product_picture='"D:\schoolwork\sem 2\App development project\App-Development-Website\picture1.jpeg"')
        #product2 = Product(item='Product 2', description='Description for Product 2', price=29.99, in_stock='5', product_picture='picture2.jpg')
        #product3 = Product(item='Product 3', description='Description for Product 3', price=50.99, in_stock='4', product_picture='picture3.jpg')
        #product4 = Product(item='Product 4', description='Description for Product 3', price=50.99, in_stock='4', product_picture='picture3.jpg') 
        #product5 = Product(item='Product 5', description='Description for Product 3', price=50.99, in_stock='4', product_picture='picture3.jpg')
        #product6 = Product(item='Product 6', description='Description for Product 3', price=50.99, in_stock='4', product_picture='picture3.jpg') 
        db.session.add(product1)
        #db.session.add(product2)
        #db.session.add(product3)
        #db.session.add(product4)
        #db.session.add(product5)
        #db.session.add(product6)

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
        quantity = int(request.form.get('quantity', 1))

        product = Product.query.get(product_id)
        if product:
            cart_item = CartItem.query.filter_by(product_id=product_id, session_id=session['cart_session_id']).first()

            if cart_item:
                cart_item.quantity += quantity
            else:
                cart_item = CartItem(product_id=product_id, quantity=quantity, session_id=session['cart_session_id'])
                db.session.add(cart_item)

            db.session.commit()

    products = Product.query.all()

    
    return render_template('customer.html', products=products)

app.register_blueprint(cart_bp)



if __name__ == "__main__":
    app.run(debug=True)



