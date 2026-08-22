from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=0)
    type = db.Column(db.String(50), nullable=False)
    parts = db.Column(db.Integer, nullable=False)
    subject = db.Column(db.String(50), nullable=False)
    category = db.Column(db.String(3), nullable=False)

    def __repr__(self):
        return '<Item %r>' % self.name

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    address = db.Column(db.String(255), nullable=False)
    date = db.Column(db.Date, nullable=False)
    user = db.relationship('User', backref='orders')
    item = db.relationship('Item', backref=db.backref('orders', lazy=True))

    def __repr__(self):
        return '<Order %r>' % self.name

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(50), nullable=False)
    surname = db.Column(db.String(50), nullable=False)
    user_type = db.Column(db.String, nullable=False, default="пользователь")
    date = db.Column(db.Date, nullable=False)

    def __repr__(self):
        return f'<User {self.username}>'

class Delivery_info(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    track_number = db.Column(db.Integer, nullable=False)
    delivery_date = db.Column(db.Date, nullable=False)
    overall = db.Column(db.Integer, nullable=False)
    order = db.relationship('Order', backref=db.backref('delivery_info', lazy=True))

    def __repr__(self):
        return '<Delivery_info %r>' % self.name