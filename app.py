from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_change_in_production'
DATABASE = 'voting_system.db'

# ============ DATABASE FUNCTIONS ============

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Admin table
    c.execute('''CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Students table
    c.execute('''CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roll_no TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        name TEXT NOT NULL,
        class_section TEXT NOT NULL,
        has_voted INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Candidates table
    c.execute('''CREATE TABLE IF NOT EXISTS candidates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        position TEXT NOT NULL,
        class_section TEXT NOT NULL,
        photo_url TEXT,
        description TEXT,
        votes INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Votes table (audit trail)
    c.execute('''CREATE TABLE IF NOT EXISTS votes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        candidate_id INTEGER NOT NULL,
        position TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (student_id) REFERENCES students(id),
        FOREIGN KEY (candidate_id) REFERENCES candidates(id)
    )''')
    
    # Positions table
    c.execute('''CREATE TABLE IF NOT EXISTS positions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        description TEXT,
        class_section TEXT NOT NULL,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    conn.commit()
    conn.close()

# Initialize database if not exists
if not os.path.exists(DATABASE):
    init_db()

# ============ HOME & INDEX ROUTES ============

@app.route('/')
def index():
    """Home page with login options"""
    return render_template('index.html')

# ============ ADMIN ROUTES ============

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'success': False, 'message': 'Username and password required'}), 400
        
        conn = get_db_connection()
        admin = conn.execute('SELECT * FROM admin WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if admin and check_password_hash(admin['password'], password):
            session['admin_id'] = admin['id']
            session['username'] = admin['username']
            session['is_admin'] = True
            return jsonify({'success': True, 'message': 'Admin login successful!'}), 200
        
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    return render_template('admin_login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard"""
    if 'is_admin' not in session or not session['is_admin']:
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    
    # Statistics
    total_students = conn.execute('SELECT COUNT(*) as count FROM students').fetchone()['count']
    total_voted = conn.execute('SELECT COUNT(*) as count FROM students WHERE has_voted = 1').fetchone()['count']
    total_candidates = conn.execute('SELECT COUNT(*) as count FROM candidates').fetchone()['count']
    
    # Get all candidates with vote counts
    candidates = conn.execute('SELECT * FROM candidates ORDER BY votes DESC').fetchall()
    
    conn.close()
    
    return render_template('admin_dashboard.html', 
                         total_students=total_students,
                         total_voted=total_voted,
                         total_candidates=total_candidates,
                         candidates=candidates)

@app.route('/admin/add-candidate', methods=['POST'])
def admin_add_candidate():
    """Add new candidate"""
    if 'is_admin' not in session or not session['is_admin']:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.get_json()
    name = data.get('name')
    position = data.get('position')
    class_section = data.get('class_section')
    description = data.get('description', '')
    
    try:
        conn = get_db_connection()
        c = conn.cursor()
        c.execute('''INSERT INTO candidates (name, position, class_section, description, votes)
                    VALUES (?, ?, ?, ?, 0)''',
                 (name, position, class_section, description))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Candidate added successfully'}), 201
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/admin/add-student', methods=['POST'])
def admin_add_student():
    """Add new student"""
    if 'is_admin' not in session or not session['is_admin']:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.get_json()
    roll_no = data.get('roll_no')
    password = data.get('password')
    name = data.get('name')
    class_section = data.get('class_section')
    
    try:
        conn = get_db_connection()
        c = conn.cursor()
        hashed_password = generate_password_hash(password)
        c.execute('''INSERT INTO students (roll_no, password, name, class_section, has_voted)
                    VALUES (?, ?, ?, ?, 0)''',
                 (roll_no, hashed_password, name, class_section))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Student added successfully'}), 201
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Roll number already exists'}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/admin/add-position', methods=['POST'])
def admin_add_position():
    """Add new position"""
    if 'is_admin' not in session or not session['is_admin']:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.get_json()
    name = data.get('name')
    class_section = data.get('class_section')
    description = data.get('description', '')
    
    try:
        conn = get_db_connection()
        c = conn.cursor()
        c.execute('''INSERT INTO positions (name, description, class_section, is_active)
                    VALUES (?, ?, ?, 1)''',
                 (name, description, class_section))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Position added successfully'}), 201
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Position already exists'}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/admin/results')
def admin_results():
    """View voting results"""
    if 'is_admin' not in session or not session['is_admin']:
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    
    # Get positions
    positions = conn.execute('SELECT DISTINCT position FROM candidates ORDER BY position').fetchall()
    
    # Get results by position
    results = {}
    for pos in positions:
        candidates = conn.execute(
            'SELECT * FROM candidates WHERE position = ? ORDER BY votes DESC',
            (pos['position'],)
        ).fetchall()
        results[pos['position']] = candidates
    
    conn.close()
    
    return render_template('admin_results.html', results=results)

# ============ STUDENT ROUTES ============

@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    """Student login page"""
    if request.method == 'POST':
        data = request.get_json()
        roll_no = data.get('roll_no')
        password = data.get('password')
        
        if not roll_no or not password:
            return jsonify({'success': False, 'message': 'Roll number and password required'}), 400
        
        conn = get_db_connection()
        student = conn.execute('SELECT * FROM students WHERE roll_no = ?', (roll_no,)).fetchone()
        conn.close()
        
        if student and check_password_hash(student['password'], password):
            session['student_id'] = student['id']
            session['roll_no'] = student['roll_no']
            session['name'] = student['name']
            session['class_section'] = student['class_section']
            session['has_voted'] = student['has_voted']
            session['is_student'] = True
            return jsonify({'success': True, 'message': 'Login successful!'}), 200
        
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    return render_template('student_login.html')

@app.route('/student/voting')
def student_voting():
    """Voting page for students"""
    if 'is_student' not in session or not session['is_student']:
        return redirect(url_for('student_login'))
    
    conn = get_db_connection()
    
    # Get positions for student's class
    positions = conn.execute(
        'SELECT * FROM positions WHERE class_section = ? AND is_active = 1',
        (session['class_section'],)
    ).fetchall()
    
    # Get candidates grouped by position
    candidates_dict = {}
    for position in positions:
        candidates = conn.execute(
            'SELECT * FROM candidates WHERE position = ? AND class_section = ?',
            (position['name'], session['class_section'])
        ).fetchall()
        candidates_dict[position['name']] = candidates
    
    conn.close()
    
    return render_template('student_voting.html',
                         positions=positions,
                         candidates_dict=candidates_dict,
                         has_voted=session.get('has_voted', 0))

@app.route('/api/vote', methods=['POST'])
def submit_vote():
    """Submit student vote"""
    if 'is_student' not in session or not session['is_student']:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    conn = get_db_connection()
    student = conn.execute('SELECT has_voted FROM students WHERE id = ?',
                          (session['student_id'],)).fetchone()
    
    if student['has_voted']:
        conn.close()
        return jsonify({'success': False, 'message': 'You have already voted'}), 403
    
    data = request.get_json()
    votes_data = data.get('votes', {})
    
    try:
        c = conn.cursor()
        
        # Record votes
        for position, candidate_id in votes_data.items():
            if candidate_id:
                c.execute('''INSERT INTO votes (student_id, candidate_id, position)
                            VALUES (?, ?, ?)''',
                         (session['student_id'], candidate_id, position))
                
                # Update vote count
                c.execute('UPDATE candidates SET votes = votes + 1 WHERE id = ?',
                         (candidate_id,))
        
        # Mark student as voted
        c.execute('UPDATE students SET has_voted = 1 WHERE id = ?',
                 (session['student_id'],))
        
        conn.commit()
        session['has_voted'] = 1
        conn.close()
        
        return jsonify({'success': True, 'message': 'Vote submitted successfully!'}), 200
    
    except Exception as e:
        conn.rollback()
        conn.close()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/student/results')
def student_results():
    """View results for students"""
    if 'is_student' not in session or not session['is_student']:
        return redirect(url_for('student_login'))
    
    conn = get_db_connection()
    
    # Get positions for student's class
    positions = conn.execute(
        'SELECT * FROM positions WHERE class_section = ? AND is_active = 1',
        (session['class_section'],)
    ).fetchall()
    
    # Get results
    results = {}
    for position in positions:
        candidates = conn.execute(
            'SELECT * FROM candidates WHERE position = ? AND class_section = ? ORDER BY votes DESC',
            (position['name'], session['class_section'])
        ).fetchall()
        results[position['name']] = candidates
    
    conn.close()
    
    return render_template('student_results.html', positions=positions, results=results)

# ============ LOGOUT ROUTES ============

@app.route('/admin/logout')
def admin_logout():
    """Admin logout"""
    session.clear()
    return redirect(url_for('index'))

@app.route('/student/logout')
def student_logout():
    """Student logout"""
    session.clear()
    return redirect(url_for('index'))

# ============ ERROR HANDLERS ============

@app.errorhandler(404)
def page_not_found(e):
    return render_template('error.html', error='Page not found'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('error.html', error='Server error'), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
