from flask import Blueprint, render_template, session, redirect, url_for, request, flash
from models import db, CartItem

cart_bp = Blueprint('cart', __name__)

@cart_bp.route('/cart')
def view_cart():
    cart_items = CartItem.query.filter_by(session_id=session.get('cart_session_id')).all()
    cart_subtotal = 0.0  
    subtotal_delivery_fee = 0.0  
    final_total = 0.0  
    
    for item in cart_items:
        item.subtotal = round(item.quantity * item.product.price, 2)
        cart_subtotal += item.subtotal
    
    cart_subtotal = round(cart_subtotal, 2)
    subtotal_delivery_fee = round(cart_subtotal * 0.4, 2)
    final_total = round(cart_subtotal + subtotal_delivery_fee, 2)

    cart_subtotal_str = "{:.2f}".format(cart_subtotal)
    subtotal_delivery_fee_str = "{:.2f}".format(subtotal_delivery_fee)
    final_total_str = "{:.2f}".format(final_total)

    return render_template('cart.html', cart_items=cart_items, cart_subtotal=cart_subtotal_str, subtotal_delivery_fee=subtotal_delivery_fee_str, final_total=final_total_str)
 

@cart_bp.route('/delete_cart_item/<int:cart_item_id>', methods=['POST'])
def delete_cart_item(cart_item_id):
    cart_item = CartItem.query.get(cart_item_id)

    if cart_item:
        db.session.delete(cart_item)
        db.session.commit()

    return redirect(url_for('cart.view_cart'))

@cart_bp.route('/update_quantity/<int:cart_item_id>', methods=['POST'])
def update_quantity(cart_item_id):
    cart_item = CartItem.query.get(cart_item_id)

    if cart_item:
        new_quantity = int(request.form.get('new_quantity', 1))

        if new_quantity <= int(cart_item.product.stock_number): 
            cart_item.quantity = new_quantity
            db.session.commit()
        else:
            flash('Error: Updated quantity exceeds available stock.')

    return redirect(url_for('cart.view_cart'))