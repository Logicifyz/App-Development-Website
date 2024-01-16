from flask import Flask, render_template,request,redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///stocks.db'
db = SQLAlchemy(app)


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

@app.route('/')
def index():
    return render_template('index.html')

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

