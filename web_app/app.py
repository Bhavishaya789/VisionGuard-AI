import os
import sys
import numpy as np
import tensorflow as tf
import sqlite3
from flask import Flask, request, jsonify, render_template, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from tensorflow.keras.models import load_model
from PIL import Image
import io
from werkzeug.utils import secure_filename
import time

# Add parent directory to path to import utils
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import utils

app = Flask(__name__)
app.secret_key = 'super_secret_cyberpunk_key_change_this_in_prod' # Required for session and flash messages

# Database Configuration
DB_NAME = "users.db"

# Initialize Database Manager
from database import DatabaseManager
db_manager = DatabaseManager(DB_NAME)

# Profile Pictures Configuration
UPLOAD_FOLDER = os.path.join('static', 'uploads', 'profile_pics')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Configuration - now using centralized config from utils
MODEL_PATH = utils.MODEL_PATH
IMG_SIZE = utils.IMG_SIZE  # Now 300x300
CLASS_NAMES = utils.CLASS_NAMES  # Only 3 classes: 0, 1, 2

# Load Model
print("Loading model...")
try:
    if os.path.exists(MODEL_PATH):
        model = load_model(MODEL_PATH, compile=False)
        print(f"Model loaded successfully from {MODEL_PATH}")
        print(f"Input shape: {model.input_shape}")
        print(f"Output shape: {model.output_shape}")
    else:
        print(f"Model file not found at {MODEL_PATH}")
        model = None
except Exception as e:
    print(f"Error loading model: {e}")
    model = None

@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_data = db_manager.get_user_profile(session['user_id'])
    reports = db_manager.get_user_reports(session['user_id'])
    # Format reports for display
    formatted_reports = []
    for r in reports:
        formatted_reports.append({
            'disease': r[0],
            'confidence': r[1],
            'timestamp': r[2]
        })
        
    return render_template('index.html', 
                           username=session.get('username'), 
                           reports=formatted_reports,
                           profile_pic=user_data.get('profile_pic') if user_data else None)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        success, message = db_manager.verify_user(username, password)
        
        if success:
            # Get user info to store in session
            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            c.execute("SELECT id, username FROM users WHERE username=?", (username,))
            user = c.fetchone()
            conn.close()
            
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect(url_for('home'))
        else:
            flash(message, 'error')
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        address = request.form.get('address')
        
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('register'))
            
        profile_pic_filename = None
        if 'profile_pic' in request.files:
            file = request.files['profile_pic']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(f"{int(time.time())}_{file.filename}")
                file.save(os.path.join(app.root_path, app.config['UPLOAD_FOLDER'], filename))
                profile_pic_filename = filename
        
        success, message = db_manager.register_user(username, password, full_name, email, address, profile_pic_filename)
        if success:
            flash(message, 'success')
            return redirect(url_for('login'))
        else:
            flash(message, 'error')
            
    return render_template('register.html')

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_data = db_manager.get_user_profile(session['user_id'])
    if not user_data:
        flash("User not found", "error")
        return redirect(url_for('home'))
        
    return render_template('profile.html', user=user_data)

@app.route('/update_profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    full_name = request.form.get('full_name')
    email = request.form.get('email')
    address = request.form.get('address')
    
    profile_pic_filename = None
    if 'profile_pic' in request.files:
        file = request.files['profile_pic']
        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(f"{int(time.time())}_{file.filename}")
            file.save(os.path.join(app.root_path, app.config['UPLOAD_FOLDER'], filename))
            profile_pic_filename = filename
            
    success, message = db_manager.update_user_profile(
        session['user_id'], 
        full_name=full_name, 
        email=email, 
        address=address, 
        profile_pic=profile_pic_filename
    )
    
    if success:
        flash(message, "success")
    else:
        flash(message, "error")
        
    return redirect(url_for('profile'))

@app.route('/nearby-doctors')
def nearby_doctors():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('nearby_doctors.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if model is None:
        return jsonify({'error': 'Model not loaded properly. Please check the server logs.'}), 500

    try:
        # Use utils module for consistent preprocessing
        img_array = utils.load_and_preprocess_from_bytes(io.BytesIO(file.read()))

        # Predict
        predictions = model.predict(img_array, verbose=0)
        predicted_class_idx = np.argmax(predictions[0])
        confidence = float(np.max(predictions[0]))

        # Get label using utils
        label = utils.get_class_name(predicted_class_idx)
        conf_str = f"{confidence:.2%}"

        # Save report if user is logged in
        if 'user_id' in session:
            db_manager.add_report(session['user_id'], label, conf_str)

        return jsonify({
            'class': label,
            'confidence': conf_str,
            'class_id': int(predicted_class_idx),
            'raw_predictions': predictions[0].tolist()
        })

    except Exception as e:
        return jsonify({'error': f"Prediction failed: {str(e)}"}), 500

@app.route('/history')
def get_history():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    reports = db_manager.get_user_reports(session['user_id'])
    formatted_reports = []
    for r in reports:
        formatted_reports.append({
            'disease': r[0],
            'confidence': r[1],
            'timestamp': r[2]
        })
    return jsonify(formatted_reports)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
