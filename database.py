import sqlite3
from flask import Flask

def get_db():
    db = sqlite3.connect("mydb.sqlite3")
    db.row_factory = sqlite3.Row
    return db

def init_db(app: Flask):
    with app.app_context():
        with get_db() as db:
            cursor = db.cursor()
            cursor.executescript(open("tables.sql", encoding="utf-8").read())
            db.commit()
