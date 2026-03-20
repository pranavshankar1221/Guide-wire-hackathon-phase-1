from flask import Flask, render_template
from routes.api import api
from scheduler.jobs import start_scheduler
from models.db import users
import os

app = Flask(__name__)

# Use /tmp for serverless (Vercel) read-only filesystem
if os.environ.get('VERCEL'):
     app.config['UPLOAD_FOLDER'] = '/tmp'
else:
     app.config['UPLOAD_FOLDER'] = 'static/uploads'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
app.register_blueprint(api, url_prefix='/api')

@app.route('/')
def index():
    return render_template('landing.html')

@app.route('/dashboard')
def dashboard():
    return render_template('index.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

if __name__ == '__main__':
    start_scheduler()
    print("🚀 AI Parametric Insurance Backend Started.")
    app.run(debug=True, port=5000, use_reloader=True)

