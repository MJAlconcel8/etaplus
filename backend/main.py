import os
from dotenv import load_dotenv
from flask import Flask
from flask_jwt_extended import JWTManager
from auth.routes import auth_bp
from savedroutes.routes import savedroutes_bp
from userpreferences.routes import userpreferences_bp
from extensions import db

# Import the remaining models so SQLAlchemy can create their tables.
import routehistory.routehistory
import savedroutes.savedroutes

load_dotenv()

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['GOOGLE_CLIENT_ID'] = os.getenv('GOOGLE_CLIENT_ID')
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY')

db.init_app(app)
JWTManager(app)
app.register_blueprint(auth_bp)
app.register_blueprint(savedroutes_bp)
app.register_blueprint(userpreferences_bp)

# Development-only reset: erase registered tables and recreate them at startup.
with app.app_context():
    db.create_all()


@app.route('/')
# This function serves as the entry point for the Flask application. 
def index():
    return 'Hello, World!'


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)

