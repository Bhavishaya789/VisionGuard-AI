import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

class DatabaseManager:
    def __init__(self, db_name="users.db"):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(self.base_dir, db_name)
        self.init_db()

    def init_db(self):
        """Initialize the database with users and reports tables."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS users
                     (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                      username TEXT UNIQUE, 
                      password TEXT,
                      full_name TEXT,
                      email TEXT,
                      address TEXT,
                      profile_pic TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS reports
                     (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                      user_id INTEGER, 
                      disease TEXT, 
                      confidence TEXT, 
                      timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                      FOREIGN KEY(user_id) REFERENCES users(id))''')
        conn.commit()
        conn.close()

    def add_report(self, user_id, disease, confidence):
        """Save a new report for a user."""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute("INSERT INTO reports (user_id, disease, confidence) VALUES (?, ?, ?)", 
                      (user_id, disease, confidence))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error saving report: {e}")
            return False

    def get_user_reports(self, user_id):
        """Retrieve all reports for a specific user."""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute("SELECT disease, confidence, timestamp FROM reports WHERE user_id=? ORDER BY timestamp DESC", (user_id,))
            reports = c.fetchall()
            conn.close()
            return reports
        except Exception as e:
            print(f"Error fetching reports: {e}")
            return []

    def get_user_id(self, username):
        """Get the user ID for a given username."""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute("SELECT id FROM users WHERE username=?", (username,))
            user = c.fetchone()
            conn.close()
            return user[0] if user else None
        except Exception as e:
            print(f"Error getting user id: {e}")
            return None

    def register_user(self, username, password, full_name=None, email=None, address=None, profile_pic=None):
        """
        Register a new user.
        Returns:
            (bool, str): (True, "Success message") or (False, "Error message")
        """
        try:
            hashed_pw = generate_password_hash(password)
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute("INSERT INTO users (username, password, full_name, email, address, profile_pic) VALUES (?, ?, ?, ?, ?, ?)", 
                      (username, hashed_pw, full_name, email, address, profile_pic))
            conn.commit()
            conn.close()
            return True, "Account created! Please login."
        except sqlite3.IntegrityError:
            return False, "Username already exists"
        except Exception as e:
            return False, f"Database error: {e}"

    def get_user_profile(self, user_id):
        """Retrieve full user profile data."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            c.execute("SELECT * FROM users WHERE id=?", (user_id,))
            user = c.fetchone()
            conn.close()
            return dict(user) if user else None
        except Exception as e:
            print(f"Error fetching user profile: {e}")
            return None

    def update_user_profile(self, user_id, full_name=None, email=None, address=None, profile_pic=None):
        """Update existing user profile data."""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            query = "UPDATE users SET "
            params = []
            
            updates = []
            if full_name:
                updates.append("full_name=?")
                params.append(full_name)
            if email:
                updates.append("email=?")
                params.append(email)
            if address:
                updates.append("address=?")
                params.append(address)
            if profile_pic:
                updates.append("profile_pic=?")
                params.append(profile_pic)
            
            if not updates:
                return True, "No changes to update"
                
            query += ", ".join(updates)
            query += " WHERE id=?"
            params.append(user_id)
            
            c.execute(query, params)
            conn.commit()
            conn.close()
            return True, "Profile updated successfully"
        except Exception as e:
            return False, f"Update error: {e}"

    def verify_user(self, username, password):
        """
        Verify login credentials.
        Returns:
            (bool, str): (True, "Success") or (False, "Error message")
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT password FROM users WHERE username=?", (username,))
        user = c.fetchone()
        conn.close()

        if user:
            if check_password_hash(user[0], password):
                return True, "Login successful"
            else:
                return False, "Incorrect password"
        else:
            return False, "User not found. Please create an account."

    def reset_password(self, username, new_password):
        """
        Reset user password.
        Returns:
            (bool, str): (True, "Success") or (False, "Error message")
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Check if user exists first
        c.execute("SELECT 1 FROM users WHERE username=?", (username,))
        if not c.fetchone():
            conn.close()
            return False, "Username not found"
            
        hashed_pw = generate_password_hash(new_password)
        c.execute("UPDATE users SET password=? WHERE username=?", (hashed_pw, username))
        conn.commit()
        conn.close()
        return True, "Password reset successfully! Please login."
