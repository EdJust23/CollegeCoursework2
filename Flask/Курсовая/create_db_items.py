import csv
from flask import Flask
from models import db, Item, Order, User, Delivery_info

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lego.db'

db.init_app(app)

def create_db():
    with open('info.csv', newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile, delimiter=';')
        rows = list(reader)

    for row in rows:
        row['name'] = row.pop('Name')
        row['price'] = int(row.pop('Price'))
        row['quantity'] = int(row.pop('Quantity'))
        row['type'] = row.pop('Type')
        row['parts'] = int(row.pop('Parts'))
        row['subject'] = row.pop('Subject')
        row['category'] = row.pop('Category')

    with app.app_context():
        db.create_all()

        for row in rows:
            item = Item(name=row['name'], price=row['price'], quantity=row['quantity'], type=row['type'], parts=row['parts'], subject=row['subject'], category=row['category'])
            db.session.add(item)

        db.session.commit()

        return "База данных успешно создана!"

if __name__ == "__main__":
    with app.app_context():
        create_db()