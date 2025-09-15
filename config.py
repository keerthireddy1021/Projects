from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config['SECRET_KEY'] = "college123"
app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+mysqlconnector://root:Keerthi123@localhost:3306/management"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
