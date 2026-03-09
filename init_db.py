"""
E-Voting System - Database Initialization Script
Run this once to set up the database with sample data
"""

import sqlite3
from werkzeug.security import generate_password_hash

DATABASE = 'voting_system.db'

def init_database():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    
    print("Initializing database...")
    
    # Create tables
    c.execute('''CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roll_no TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        name TEXT NOT NULL,
        class_section TEXT NOT NULL,
        has_voted INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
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
    
    c.execute('''CREATE TABLE IF NOT EXISTS votes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        candidate_id INTEGER NOT NULL,
        position TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (student_id) REFERENCES students(id),
        FOREIGN KEY (candidate_id) REFERENCES candidates(id)
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS positions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        description TEXT,
        class_section TEXT NOT NULL,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    print("✓ Tables created")
    
    # Add admin user
    try:
        admin_password = generate_password_hash('admin123')
        c.execute("INSERT INTO admin (username, password) VALUES (?, ?)", 
                 ('admin', admin_password))
        print("✓ Admin user added (username: admin, password: admin123)")
    except sqlite3.IntegrityError:
        print("✓ Admin user already exists")
    
    # Add sample students for Class A
    students_a = [
        ('10001', 'pass123', 'Rohan Kumar', 'A'),
        ('10002', 'pass123', 'Priya Singh', 'A'),
        ('10003', 'pass123', 'Rahul Patel', 'A'),
        ('10004', 'pass123', 'Ananya Gupta', 'A'),
        ('10005', 'pass123', 'Vikram Sharma', 'A'),
        ('10021','pass123','Shailesh Shinde','A')
    ]
    
    # Add sample students for Class B
    students_b = [
        ('20001', 'pass123', 'Aditya Verma', 'B'),
        ('20002', 'pass123', 'Neha Reddy', 'B'),
        ('20003', 'pass123', 'Arjun Nair', 'B'),
        ('20004', 'pass123', 'Divya Prabhu', 'B'),
        ('20005', 'pass123', 'Saurav Das', 'B'),
    ]
    
    for roll, pwd, name, sec in students_a + students_b:
        try:
            hashed_pwd = generate_password_hash(pwd)
            c.execute("INSERT INTO students (roll_no, password, name, class_section) VALUES (?, ?, ?, ?)",
                     (roll, hashed_pwd, name, sec))
        except sqlite3.IntegrityError:
            pass
    
    print("✓ Sample students added")
    
    # Add positions for Class A
    positions_a = [
        ('Class President', 'Lead the class', 'A'),
        ('Vice President', 'Support class activities', 'A'),
        ('Treasurer', 'Manage class funds', 'A'),
    ]
    
    # Add positions for Class B
    positions_b = [
        ('Class President', 'Lead the class', 'B'),
        ('Vice President', 'Support class activities', 'B'),
        ('Treasurer', 'Manage class funds', 'B'),
    ]
    
    for name, desc, sec in positions_a + positions_b:
        try:
            c.execute("INSERT INTO positions (name, description, class_section) VALUES (?, ?, ?)",
                     (name, desc, sec))
        except sqlite3.IntegrityError:
            pass
    
    print("✓ Positions added")
    
    # Add candidates for Class A
    candidates_a = [
        # President - Class A
        ('Arjun Kumar', 'Class President', 'A', 'Hardworking and dedicated'),
        ('Sneha Gupta', 'Class President', 'A', 'Organized and friendly'),
        ('Amit Singh', 'Class President', 'A', 'Good communicator'),
        
        # Vice President - Class A
        ('Riya Sharma', 'Vice President', 'A', 'Active participant'),
        ('Nikhil Patel', 'Vice President', 'A', 'Event organizer'),
        ('Pooja Kapoor', 'Vice President', 'A', 'Team player'),
        
        # Treasurer - Class A
        ('Vishal Mishra', 'Treasurer', 'A', 'Financially responsible'),
        ('Ananya Das', 'Treasurer', 'A', 'Organized'),
        ('Manish Verma', 'Treasurer', 'A', 'Trustworthy'),
    ]
    
    # Add candidates for Class B
    candidates_b = [
        # President - Class B
        ('Raj Kumar', 'Class President', 'B', 'Natural leader'),
        ('Isha Patel', 'Class President', 'B', 'Enthusiastic'),
        ('Varun Singh', 'Class President', 'B', 'Diplomatic'),
        
        # Vice President - Class B
        ('Kaushiki Nair', 'Vice President', 'B', 'Supportive'),
        ('Siddharth Gupta', 'Vice President', 'B', 'Creative thinker'),
        ('Meera Saxena', 'Vice President', 'B', 'Energetic'),
        
        # Treasurer - Class B
        ('Rohit Sharma', 'Treasurer', 'B', 'Detail-oriented'),
        ('Avni Chopra', 'Treasurer', 'B', 'Punctual'),
        ('Pranav Iyer', 'Treasurer', 'B', 'Efficient'),
    ]
    
    for name, pos, sec, desc in candidates_a + candidates_b:
        try:
            c.execute("INSERT INTO candidates (name, position, class_section, description) VALUES (?, ?, ?, ?)",
                     (name, pos, sec, desc))
        except sqlite3.IntegrityError:
            pass
    
    print("✓ Sample candidates added")
    
    conn.commit()
    conn.close()
    
    print("\n" + "="*60)
    print("✓ Database initialized successfully!")
    print("="*60)
    print("\n📚 Sample Credentials:")
    print("-" * 60)
    print("ADMIN:")
    print("  Username: admin")
    print("  Password: admin123")
    print("\nSTUDENTS (Class A):")
    print("  Roll: 10001, Password: pass123, Name: Rohan Kumar")
    print("  Roll: 10002, Password: pass123, Name: Priya Singh")
    print("  Roll: 10003, Password: pass123, Name: Rahul Patel")
    print("\nSTUDENTS (Class B):")
    print("  Roll: 20001, Password: pass123, Name: Aditya Verma")
    print("  Roll: 20002, Password: pass123, Name: Neha Reddy")
    print("  Roll: 20003, Password: pass123, Name: Arjun Nair")
    print("-" * 60)
    print("\n✓ You can now run: python app.py")
    print("✓ Then visit: http://localhost:5000")
    print("="*60)

if __name__ == '__main__':
    init_database()
