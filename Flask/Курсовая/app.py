from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from flask_login import LoginManager, login_user, current_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash
from models import db, Item, Order, User, Delivery_info
from datetime import timedelta, datetime
from reportlab.pdfgen import canvas
from string import ascii_uppercase
from random import choice, randrange
import io

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lego.db'
app.config['SECRET_KEY'] = 'secret-key-goes-here'
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/items')
def items():
    if current_user.is_authenticated and current_user.username != 'Эдвард':
        user_level = 1
    elif current_user.is_authenticated and current_user.username == 'Эдвард':
        user_level = 2
    else:
        user_level = 0
    items = Item.query.all()
    return render_template('items.html', items=items, user_level=user_level)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('items'))
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('items'))
        else:
            flash('Недействительный логин или пароль!')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('items'))
    if request.method == 'POST':
        username = request.form['username']
        if username == 'Эдвард':
            user_type = 'администратор'
        else:
            user_type = 'пользователь'
        password = request.form['password']
        email = request.form['email']
        name = request.form['name']
        surname = request.form['surname']
        date = datetime.now().date()
        user = User.query.filter_by(username=username).first()
        if user:
            flash('Логин уже занят!')
        else:
            hashed_password = generate_password_hash(password)
            new_user = User(username=username, password=hashed_password, email=email, name=name, surname=surname, user_type=user_type, date=date)
            db.session.add(new_user)
            db.session.commit()
            flash('Аккаунт успешно создан!')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('items'))

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        quantity = request.form['quantity']
        type = request.form['type']
        parts = request.form['parts']
        subject = request.form['subject']
        category = request.form['category']
        item = Item(name=name, price=price, quantity=quantity, type=type, parts=parts, subject=subject, category=category)
        db.session.add(item)
        db.session.commit()
        flash('Товар успешно добавлен!')
        return redirect(url_for('items'))
    return render_template('add.html')

@app.route('/edit/<int:item_id>', methods=['GET', 'POST'])
def edit(item_id):
    item = Item.query.get_or_404(item_id)
    if request.method == 'POST':
        item.name = request.form['name']
        item.price = request.form['price']
        item.quantity = request.form['quantity']
        item.type = request.form['type']
        item.parts = request.form['parts']
        item.subject = request.form['subject']
        item.category = request.form['category']
        db.session.commit()
        flash('Товар успешно обновлен!')
        if item.quantity <= 0:
            db.session.delete(item)
            db.session.commit()
            flash('Товар удален')
        return redirect(url_for('items'))
    return render_template('edit.html', item=item)

@app.route('/delete/<int:item_id>', methods=['GET', 'POST'])
def delete(item_id):
    item = Item.query.get_or_404(item_id)
    if request.method == 'POST':
        db.session.delete(item)
        db.session.commit()
        flash('Товар удален')
        return redirect(url_for('items'))
    return render_template('delete.html', item=item)

@app.route('/order/<int:item_id>', methods=['GET', 'POST'])
def order(item_id):
    item = Item.query.get_or_404(item_id)
    date = datetime.now().date()
    if request.method == 'POST':
        user_id = current_user.id
        item_id = item.id
        quantity = request.form['quantity']
        if int(quantity) > item.quantity:
            flash('Вы хотите заказать больше, чем у нас имеется!')
            return redirect(url_for('items'))
        elif int(quantity) <= 0:
            flash('Количество товара должно выражаться натуральным числом!')
            return redirect(url_for('items'))
        address = request.form['address']
        order = Order(user_id=user_id, item_id=item_id, quantity=quantity, address=address, date=date)
        db.session.add(order)
        db.session.commit()
        flash('Товар успешно заказан!')
        item.quantity -= int(quantity)
        if item.quantity == 0:
            db.session.delete(item)
            db.session.commit()
            flash('Товар удален')
        client_name = current_user.name
        product = item.name
        track_number = ''.join([''.join(choice(ascii_uppercase) for x in range(2)), f"{randrange(100000000,999999999)}", ''.join(choice(ascii_uppercase) for x in range(2))])
        payment_method = 'post-payment'
        delivery_date = datetime.now().date() + timedelta(5)
        overall = item.price * int(quantity)
        delivery = Delivery_info(order_id=order.id, track_number=track_number, delivery_date=delivery_date, overall=overall)
        db.session.add(delivery)
        db.session.commit()

        global receipt_text
        receipt_text = (
            f"Receipt\n"
            f"----------------------------\n"
            f"Client Name: {client_name}\n"
            f"Product: {product}\n"
            f"Track number: {track_number}\n"
            f"Payment Method: {payment_method}\n"
            f"Estimated delivery date: {delivery_date}\n"
            f"Overall: {overall} rub.\n"
            f"----------------------------\n"
            f"Thank you for your payment!"
        )

        pdf_buffer = io.BytesIO()
        c = canvas.Canvas(pdf_buffer)
        c.drawString(100, 750, "Payment Receipt")
        c.drawString(100, 730, "----------------------------")

        y_position = 710
        for line in receipt_text.split("\n"):
            c.drawString(100, y_position, line)
            y_position -= 20

        c.save()
        pdf_buffer.seek(0)

        return send_file(pdf_buffer, as_attachment=True, download_name="receipt.pdf", mimetype="application/pdf")
    return render_template('order.html', item=item, date=date)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)