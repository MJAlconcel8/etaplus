import os
from dotenv import load_dotenv
from flask import Flask

load_dotenv()

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


@app.route('/')
# This function serves as the entry point for the Flask application. 
def index():
    return 'Hello, World!'


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)

