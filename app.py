import os
import sqlite3
from datetime import datetime
import html
from flask import Flask, request, render_template, redirect, url_for, g

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_demo'
DATABASE = str(os.path.join(app.root_path, 'database.db'))

# Defenses Toggle
app.config['SECURE_MODE'] = False

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            attack_type TEXT,
            payload TEXT,
            defense_state TEXT,
            result TEXT
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT
        )
    ''')
    db.commit()
    db.close()

# Call init_db on startup
init_db()

def log_attack(attack_type, payload, result):
    defense_state = 'ON' if app.config['SECURE_MODE'] else 'OFF'
    db = get_db()
    db.execute('INSERT INTO logs (attack_type, payload, defense_state, result) VALUES (?, ?, ?, ?)',
               (attack_type, payload, defense_state, result))
    db.commit()

def sanitize_input(input_str):
    """Basic input sanitization - removes simple <script> tags and JS events for demonstration"""
    if not input_str:
        return input_str
    # Rudimentary sanitization for demo purposes
    sanitized = input_str.replace('<script>', '').replace('</script>', '')
    sanitized = sanitized.replace('javascript:', '')
    sanitized = sanitized.replace('onerror=', 'disabled=')
    sanitized = sanitized.replace('onload=', 'disabled=')
    return sanitized

@app.after_request
def apply_csp(response):
    if app.config['SECURE_MODE']:
        # Strict CSP for secure mode
        # We allow tailwind CDN and inline styles for the demo design, but block inline scripts.
        # We assign a nonce to our legitimate script.
        response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'nonce-random123'; style-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com; img-src 'self' data: http://www.w3.org;"
    
    # We turn off browser's built in XSS auditor for complete demonstration purposes.
    response.headers['X-XSS-Protection'] = '0'
    return response

@app.context_processor
def inject_now():
    return {'now': datetime.utcnow()}

@app.route('/')
def index():
    return render_template('index.html', secure_mode=app.config['SECURE_MODE'])

@app.route('/toggle_mode', methods=['POST'])
def toggle_mode():
    app.config['SECURE_MODE'] = not app.config['SECURE_MODE']
    return redirect(request.referrer or url_for('index'))

@app.route('/stored', methods=['GET', 'POST'])
def stored():
    db = get_db()
    if request.method == 'POST':
        content = request.form.get('content', '')
        
        # Analyze payload for logging
        is_attack = '<script' in content.lower() or 'onerror' in content.lower() or 'javascript:' in content.lower()
        
        # Apply Input Sanitization if Secure Mode is ON
        if app.config['SECURE_MODE']:
            content = sanitize_input(content)
            if is_attack:
                # Log as blocked since we sanitized it. The remaining payload might render safely.
                log_attack('Stored XSS', request.form.get('content', ''), 'BLOCKED (Sanitized / Encoded)')
            
            # NOTE: HTML encoding is handled by Jinja2 automatically for {{ content }} but we explicitly encode sometimes for demo.
        else:
            if is_attack:
                log_attack('Stored XSS', content, 'SUCCEEDED')
        
        db.execute('INSERT INTO posts (content) VALUES (?)', (content,))
        db.commit()
        return redirect(url_for('stored'))
        
    posts = db.execute('SELECT * FROM posts ORDER BY id DESC').fetchall()
    return render_template('stored.html', posts=posts, secure_mode=app.config['SECURE_MODE'])

@app.route('/reflected')
def reflected():
    query = request.args.get('q', '')
    is_attack = '<script' in query.lower() or 'onerror' in query.lower() or 'javascript:' in query.lower()
    
    if app.config['SECURE_MODE']:
        if is_attack:
           log_attack('Reflected XSS', query, 'BLOCKED (Encoded/CSP)')
        # In secure mode, we explicitly encode it to show defense in Python (Jinja also autoescapes, but we show the code path)
        encoded_query = html.escape(query)
    else:
        if is_attack:
           log_attack('Reflected XSS', query, 'SUCCEEDED')
        encoded_query = query # vulnerable variable, rendered with |safe
        
    return render_template('reflected.html', query=encoded_query, secure_mode=app.config['SECURE_MODE'])

@app.route('/dom')
def dom_xss():
    return render_template('dom.html', secure_mode=app.config['SECURE_MODE'])

@app.route('/api/log_dom_attack', methods=['POST'])
def log_dom_attack():
    # Helper to log DOM attacks driven by client-side JS.
    data = request.json
    payload = data.get('payload', '')
    result = data.get('result', '')
    log_attack('DOM-based XSS', payload, result)
    return {'status': 'logged'}

@app.route('/api/check_defense')
def check_defense():
    return {'secure_mode': app.config['SECURE_MODE']}

@app.route('/logs')
def logs():
    db = get_db()
    logs = db.execute('SELECT * FROM logs ORDER BY timestamp DESC').fetchall()
    return render_template('logs.html', logs=logs, secure_mode=app.config['SECURE_MODE'])

@app.route('/reset')
def reset_db():
    db = get_db()
    db.execute('DELETE FROM posts')
    db.execute('DELETE FROM logs')
    db.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000, host='127.0.0.1')
