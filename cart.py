from flask import Blueprint, render_template, session
from models import db, Product, CartItem

cart_bp = Blueprint('cart', __name__)

@cart_bp.route('/cart')
def view_cart():
    cart_items = CartItem.query.filter_by(session_id=session.get('cart_session_id')).all()
    return render_template('cart.html', cart_items=cart_items)
 
