#!/usr/bin/env python3
"""
FIM - Foreigner in Malaysia
Python Flask Web Application

A language-first, worker-focused route to official Malaysian services.
"""

import os
import json
from datetime import datetime
from functools import wraps

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
from dotenv import load_dotenv
import cv2
import numpy as np
import base64
from io import BytesIO
from PIL import Image

from supabase import create_client, Client
from supabase_auth.errors import AuthApiError

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

CORS(app)

# Supabase Configuration
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Load translations and data
with open('config/languages.json', 'r', encoding='utf-8') as f:
    LANGUAGES = json.load(f)

with open('config/services.json', 'r', encoding='utf-8') as f:
    SERVICES = json.load(f)

def login_required(f):
    """Decorator to require user login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_user_language():
    """Get user's preferred language"""
    language = session.get('language', 'english')
    return language.lower()

def get_language_copy(language='english'):
    """Get language-specific copy"""
    lang_key = language.lower()
    if lang_key in LANGUAGES:
        return LANGUAGES[lang_key]
    return LANGUAGES['english']

# ============================================================================
# ROUTES - Main Pages
# ============================================================================

@app.route('/')
def index():
    """Home page - Language selection"""
    user_id = session.get('user_id')
    return render_template('index.html', 
                         languages=LANGUAGES,
                         user_id=user_id)

@app.route('/set-language/<language>', methods=['POST'])
def set_language(language):
    """Set user's language preference"""
    if language.lower() in LANGUAGES:
        session['language'] = language.lower()
    return redirect(url_for('services'))

@app.route('/services')
def services():
    """Services page"""
    language = get_user_language()
    copy = get_language_copy(language)
    user_id = session.get('user_id')
    
    return render_template('services.html',
                         language=language,
                         copy=copy,
                         services=SERVICES,
                         user_id=user_id)

# ============================================================================
# ROUTES - Authentication
# ============================================================================

@app.route('/login')
def login():
    """Login page"""
    language = get_user_language()
    copy = get_language_copy(language)
    return render_template('auth/login.html', language=language, copy=copy)

@app.route('/register')
def register():
    """Registration page"""
    language = get_user_language()
    copy = get_language_copy(language)
    return render_template('auth/register.html', language=language, copy=copy)

@app.route('/api/auth/signup', methods=['POST'])
def api_signup():
    """Sign up endpoint"""
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400
    
    if len(password) < 8:
        return jsonify({'error': 'Password must be at least 8 characters'}), 400
    
    try:
        response = supabase.auth.sign_up({
            'email': email,
            'password': password,
        })
        return jsonify({'success': True, 'message': 'Check your email to verify'}), 201
    except AuthApiError as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/auth/signin', methods=['POST'])
def api_signin():
    """Sign in endpoint"""
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400
    
    try:
        response = supabase.auth.sign_in_with_password({
            'email': email,
            'password': password,
        })
        
        session['user_id'] = response.user.id
        session['email'] = response.user.email
        
        return jsonify({'success': True, 'redirect': url_for('services')}), 200
    except AuthApiError as e:
        return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/logout')
def logout():
    """Logout endpoint"""
    session.clear()
    return redirect(url_for('index'))

# ============================================================================
# ROUTES - Tools
# ============================================================================

@app.route('/qr-scanner')
def qr_scanner():
    """QR code scanner page"""
    language = get_user_language()
    copy = get_language_copy(language)
    return render_template('tools/qr_scanner.html', language=language, copy=copy)

@app.route('/api/scan-qr', methods=['POST'])
def api_scan_qr():
    """Scan QR code from uploaded image"""
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    try:
        from pyzbar import pyzbar

        # Read image
        img = Image.open(file.stream)
        img_array = np.array(img)
        
        # Decode QR code
        results = pyzbar.decode(img_array)
        
        if not results:
            return jsonify({'error': 'No QR code found', 'data': None}), 200
        
        # Extract data from first QR code found
        qr_data = results[0].data.decode('utf-8')
        
        return jsonify({
            'success': True,
            'data': qr_data,
            'count': len(results)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ============================================================================
# ROUTES - Community Portal
# ============================================================================

@app.route('/community')
def community():
    """Community portal page"""
    language = get_user_language()
    copy = get_language_copy(language)
    user_id = session.get('user_id')
    
    return render_template('community/portal.html',
                         language=language,
                         copy=copy,
                         user_id=user_id)

@app.route('/api/community/updates')
def api_community_updates():
    """Get community updates from Supabase"""
    try:
        response = supabase.table('official_updates').select('*').eq(
            'state', 'published'
        ).order('published_at', desc=True).limit(8).execute()
        
        return jsonify(response.data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/community/posts')
def api_community_posts():
    """Get community posts from Supabase"""
    try:
        response = supabase.table('community_posts').select('*').eq(
            'moderation_state', 'published'
        ).order('created_at', desc=True).limit(40).execute()
        
        return jsonify(response.data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================================================
# ROUTES - About & Contact
# ============================================================================

@app.route('/about')
def about():
    """About page"""
    language = get_user_language()
    copy = get_language_copy(language)
    return render_template('about.html', language=language, copy=copy)

@app.route('/contact')
def contact():
    """Contact page"""
    language = get_user_language()
    copy = get_language_copy(language)
    return render_template('contact.html', language=language, copy=copy)

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    language = get_user_language()
    copy = get_language_copy(language)
    return render_template('errors/404.html', language=language, copy=copy), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    language = get_user_language()
    copy = get_language_copy(language)
    return render_template('errors/500.html', language=language, copy=copy), 500

if __name__ == '__main__':
    app.run(
        debug=os.getenv('FLASK_DEBUG', True),
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5000))
    )
