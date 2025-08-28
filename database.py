# CalcQuest Database Manager
# Handles all database operations using MySQL

import mysql.connector
from mysql.connector import Error
import os
from datetime import datetime
import json

class DatabaseManager:
    def __init__(self):
        """
        Initialize database connection
        Update these credentials for your MySQL setup
        """
        self.config = {
            'host': os.environ.get('DB_HOST', 'localhost'),
            'port': os.environ.get('DB_PORT', 3306),
            'user': os.environ.get('DB_USER', 'calcquest_user'),
            'password': os.environ.get('DB_PASSWORD', 'calcquest_pass'),
            'database': os.environ.get('DB_NAME', 'calcquest_db'),
            'charset': 'utf8mb4',
            'collation': 'utf8mb4_unicode_ci',
            'autocommit': True
        }
        
        # For development, we'll use SQLite as fallback
        self.use_sqlite = os.environ.get('USE_SQLITE', 'True').lower() == 'true'
        self.sqlite_db = 'calcquest.db'
        
    def get_connection(self):
        """Get database connection"""
        if self.use_sqlite:
            import sqlite3
            conn = sqlite3.connect(self.sqlite_db)
            conn.row_factory = sqlite3.Row  # Enable dict-like access
            return conn
        else:
            return mysql.connector.connect(**self.config)
    
    def init_database(self):
        """Initialize database with all required tables"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if self.use_sqlite:
                self._create_sqlite_tables(cursor)
            else:
                self._create_mysql_tables(cursor)
            
            # Insert sample quiz questions
            self._insert_sample_questions(cursor)
            
            conn.commit()
            cursor.close()
            conn.close()
            
            print("✅ Database initialized successfully")
            
        except Exception as e:
            print(f"❌ Database initialization error: {str(e)}")
    
    def _create_sqlite_tables(self, cursor):
        """Create SQLite tables"""
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username VARCHAR(50) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                total_score INTEGER DEFAULT 0,
                current_level INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Quiz questions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quiz_questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level INTEGER NOT NULL,
                question TEXT NOT NULL,
                options TEXT NOT NULL,
                correct_answer INTEGER NOT NULL,
                concept VARCHAR(200) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Quiz completions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quiz_completions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                level INTEGER NOT NULL,
                score INTEGER NOT NULL,
                accuracy REAL DEFAULT 0,
                time_spent INTEGER DEFAULT 0,
                completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Quiz answers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quiz_answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                completion_id INTEGER NOT NULL,
                question_id INTEGER NOT NULL,
                selected_answer INTEGER,
                is_correct BOOLEAN NOT NULL,
                points INTEGER DEFAULT 0,
                time_spent INTEGER DEFAULT 0,
                FOREIGN KEY (completion_id) REFERENCES quiz_completions(id),
                FOREIGN KEY (question_id) REFERENCES quiz_questions(id)
            )
        ''')
        
        # Badges table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS badges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                badge_name VARCHAR(100) NOT NULL,
                earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                UNIQUE(user_id, badge_name)
            )
        ''')
        
        # User feedback table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                message TEXT NOT NULL,
                submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
    
    def _create_mysql_tables(self, cursor):
        """Create MySQL tables"""
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                total_score INT DEFAULT 0,
                current_level INT DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_email (email),
                INDEX idx_total_score (total_score)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''')
        
        # Quiz questions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quiz_questions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                level INT NOT NULL,
                question TEXT NOT NULL,
                options JSON NOT NULL,
                correct_answer INT NOT NULL,
                concept VARCHAR(200) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_level (level)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''')
        
        # Quiz completions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quiz_completions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                level INT NOT NULL,
                score INT NOT NULL,
                accuracy DECIMAL(5,2) DEFAULT 0,
                time_spent INT DEFAULT 0,
                completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                INDEX idx_user_level (user_id, level),
                INDEX idx_completed_at (completed_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''')
        
        # Quiz answers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quiz_answers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                completion_id INT NOT NULL,
                question_id INT NOT NULL,
                selected_answer INT,
                is_correct BOOLEAN NOT NULL,
                points INT DEFAULT 0,
                time_spent INT DEFAULT 0,
                FOREIGN KEY (completion_id) REFERENCES quiz_completions(id) ON DELETE CASCADE,
                FOREIGN KEY (question_id) REFERENCES quiz_questions(id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''')
        
        # Badges table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS badges (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                badge_name VARCHAR(100) NOT NULL,
                earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                UNIQUE KEY unique_user_badge (user_id, badge_name),
                INDEX idx_user_id (user_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''')
        
        # User feedback table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_feedback (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                message TEXT NOT NULL,
                submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                INDEX idx_submitted_at (submitted_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        ''')
    
    def _insert_sample_questions(self, cursor):
        """Insert sample calculus questions for all levels"""
        
        # Check if questions already exist
        cursor.execute("SELECT COUNT(*) FROM quiz_questions")
        count = cursor.fetchone()[0] if self.use_sqlite else cursor.fetchone()[0]
        
        if count > 0:
            return  # Questions already inserted
        
        questions = [
            # Level 1: Introduction to Limits
            (1, "What is the limit of f(x) = 3x + 2 as x approaches 4?", 
             '["10", "12", "14", "16"]', 2, "Direct substitution in limits"),
            (1, "What does lim(x→∞) 1/x equal?", 
             '["0", "1", "∞", "undefined"]', 0, "Limits at infinity"),
            (1, "If lim(x→2) f(x) = 5, what can we say about f(2)?", 
             '["f(2) = 5", "f(2) may not exist", "f(2) > 5", "f(2) < 5"]', 1, "Limit vs function value"),
            (1, "What is lim(x→0) sin(x)/x?", 
             '["0", "1", "∞", "undefined"]', 1, "Important trigonometric limit"),
            (1, "The limit lim(x→3) (x²-9)/(x-3) equals:", 
             '["0", "3", "6", "9"]', 2, "Limits with indeterminate forms"),
            
            # Level 2: Basic Derivatives
            (2, "What is the derivative of f(x) = x³?", 
             '["x²", "3x²", "3x³", "x³/3"]', 1, "Power rule"),
            (2, "If f(x) = 5x + 7, what is f\'(x)?", 
             '["5", "7", "5x", "12"]', 0, "Derivative of linear functions"),
            (2, "The derivative of a constant is:", 
             '["1", "0", "the constant itself", "undefined"]', 1, "Derivative of constants"),
            (2, "What is d/dx(sin(x))?", 
             '["-cos(x)", "cos(x)", "-sin(x)", "sin(x)"]', 1, "Derivative of sine function"),
            (2, "If f(x) = e^x, then f\'(x) = ?", 
             '["e^x", "xe^(x-1)", "e", "1"]', 0, "Derivative of exponential function"),
            
            # Level 3: Derivative Rules
            (3, "Using the product rule, what is d/dx[x²·sin(x)]?", 
             '["2x·sin(x)", "x²·cos(x)", "2x·sin(x) + x²·cos(x)", "2x·cos(x) + x²·sin(x)"]', 2, "Product rule"),
            (3, "What is the derivative of f(x) = (3x + 1)⁵?", 
             '["5(3x + 1)⁴", "15(3x + 1)⁴", "3(3x + 1)⁴", "(3x + 1)⁴"]', 1, "Chain rule"),
            (3, "Using the quotient rule, d/dx[x/(x+1)] = ?", 
             '["1/(x+1)²", "1/(x+1)", "x/(x+1)²", "1"]', 0, "Quotient rule"),
            (3, "What is d/dx[ln(x²)]?", 
             '["1/x²", "2/x", "2x", "1/x"]', 1, "Chain rule with logarithms"),
            (3, "If y = x^x, then dy/dx = ?", 
             '["x^x", "x^x(1 + ln(x))", "x^(x-1)", "x^x·ln(x)"]', 1, "Logarithmic differentiation"),
            
            # Level 4: Basic Integrals
            (4, "What is ∫x² dx?", 
             '["x³/3 + C", "x³ + C", "2x + C", "x²/2 + C"]', 0, "Power rule for integration"),
            (4, "∫sin(x) dx = ?", 
             '["cos(x) + C", "-cos(x) + C", "sin(x) + C", "-sin(x) + C"]', 1, "Integration of sine function"),
            (4, "What is ∫1/x dx?", 
             '["x²/2 + C", "ln|x| + C", "1/x² + C", "x + C"]', 1, "Integration of 1/x"),
            (4, "∫e^x dx = ?", 
             '["e^x + C", "xe^x + C", "e^x/x + C", "x·e^x + C"]', 0, "Integration of exponential function"),
            (4, "What is ∫(3x² + 2x + 1) dx?", 
             '["x³ + x² + x + C", "6x + 2 + C", "3x³ + 2x² + x + C", "x³ + x² + x"]', 0, "Integration of polynomials"),
            
            # Level 5: Integration Techniques
            (5, "Using substitution, ∫2x(x² + 1)³ dx = ?", 
             '["(x² + 1)⁴/4 + C", "(x² + 1)⁴/2 + C", "2(x² + 1)⁴ + C", "(x² + 1)³ + C"]', 0, "Integration by substitution"),
            (5, "∫x·e^x dx using integration by parts = ?", 
             '["e^x + C", "x·e^x - e^x + C", "x·e^x + C", "e^x(x + 1) + C"]', 1, "Integration by parts"),
            (5, "What is ∫1/(x² + 1) dx?", 
             '["ln(x² + 1) + C", "arctan(x) + C", "1/(x² + 1) + C", "x/(x² + 1) + C"]', 1, "Integration of inverse trigonometric functions"),
            (5, "∫sin²(x) dx = ?", 
             '["x/2 - sin(2x)/4 + C", "-cos²(x) + C", "sin(x) + C", "x - sin(2x)/2 + C"]', 0, "Trigonometric integration"),
            (5, "Using partial fractions, ∫1/((x-1)(x+2)) dx = ?", 
             '["ln|x-1| - ln|x+2| + C", "(1/3)ln|x-1| - (1/3)ln|x+2| + C", "(1/3)ln|(x-1)/(x+2)| + C", "ln|(x-1)/(x+2)| + C"]', 2, "Partial fraction decomposition")
        ]
        
        for question in questions:
            if self.use_sqlite:
                cursor.execute('''
                    INSERT INTO quiz_questions (level, question, options, correct_answer, concept)
                    VALUES (?, ?, ?, ?, ?)
                ''', question)
            else:
                cursor.execute('''
                    INSERT INTO quiz_questions (level, question, options, correct_answer, concept)
                    VALUES (%s, %s, %s, %s, %s)
                ''', question)
    
    # User Management Methods
    def create_user(self, username, email):
        """Create a new user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_sqlite:
                cursor.execute('''
                    INSERT INTO users (username, email) VALUES (?, ?)
                ''', (username, email))
                user_id = cursor.lastrowid
            else:
                cursor.execute('''
                    INSERT INTO users (username, email) VALUES (%s, %s)
                ''', (username, email))
                user_id = cursor.lastrowid
            
            conn.commit()
            return user_id
            
        finally:
            cursor.close()
            conn.close()
    
    def get_user_by_email(self, email):
        """Get user by email"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_sqlite:
                cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
            else:
                cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
            
            row = cursor.fetchone()
            if row:
                columns = [desc[0] for desc in cursor.description]
                return dict(zip(columns, row))
            return None
            
        finally:
            cursor.close()
            conn.close()
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_sqlite:
                cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
            else:
                cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))
            
            row = cursor.fetchone()
            if row:
                columns = [desc[0] for desc in cursor.description]
                return dict(zip(columns, row))
            return None
            
        finally:
            cursor.close()
            conn.close()
    
    def update_user_progress(self, user_id, additional_score, level):
        """Update user's total score and current level"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_sqlite:
                cursor.execute('''
                    UPDATE users 
                    SET total_score = total_score + ?, 
                        current_level = MAX(current_level, ?),
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (additional_score, level, user_id))
            else:
                cursor.execute('''
                    UPDATE users 
                    SET total_score = total_score + %s, 
                        current_level = GREATEST(current_level, %s),
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                ''', (additional_score, level, user_id))
            
            conn.commit()
            
        finally:
            cursor.close()
            conn.close()
    
    # Quiz Methods
    def get_quiz_questions(self, level):
        """Get quiz questions for a specific level"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_sqlite:
                cursor.execute('SELECT * FROM quiz_questions WHERE level = ?', (level,))
            else:
                cursor.execute('SELECT * FROM quiz_questions WHERE level = %s', (level,))
            
            rows = cursor.fetchall()
            questions = []
            
            for row in rows:
                columns = [desc[0] for desc in cursor.description]
                question = dict(zip(columns, row))
                
                # Parse options JSON
                if isinstance(question['options'], str):
                    question['options'] = json.loads(question['options'])
                
                questions.append(question)
            
            return questions
            
        finally:
            cursor.close()
            conn.close()
    
    def save_quiz_completion(self, user_id, level, score, accuracy, time_spent):
        """Save quiz completion record"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_sqlite:
                cursor.execute('''
                    INSERT INTO quiz_completions (user_id, level, score, accuracy, time_spent)
                    VALUES (?, ?, ?, ?, ?)
                ''', (user_id, level, score, accuracy, time_spent))
            else:
                cursor.execute('''
                    INSERT INTO quiz_completions (user_id, level, score, accuracy, time_spent)
                    VALUES (%s, %s, %s, %s, %s)
                ''', (user_id, level, score, accuracy, time_spent))
            
            completion_id = cursor.lastrowid
            conn.commit()
            return completion_id
            
        finally:
            cursor.close()
            conn.close()
    
    def save_quiz_answer(self, completion_id, question_id, selected_answer, is_correct, points, time_spent):
        """Save individual quiz answer"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_sqlite:
                cursor.execute('''
                    INSERT INTO quiz_answers (completion_id, question_id, selected_answer, is_correct, points, time_spent)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (completion_id, question_id, selected_answer, is_correct, points, time_spent))
            else:
                cursor.execute('''
                    INSERT INTO quiz_answers (completion_id, question_id, selected_answer, is_correct, points, time_spent)
                    VALUES (%s, %s, %s, %s, %s, %s)
                ''', (completion_id, question_id, selected_answer, is_correct, points, time_spent))
            
            conn.commit()
            
        finally:
            cursor.close()
            conn.close()
    
    # Badge Methods
    def award_badge(self, user_id, badge_name):
        """Award a badge to user (if not already earned)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_sqlite:
                cursor.execute('''
                    INSERT OR IGNORE INTO badges (user_id, badge_name)
                    VALUES (?, ?)
                ''', (user_id, badge_name))
            else:
                cursor.execute('''
                    INSERT IGNORE INTO badges (user_id, badge_name)
                    VALUES (%s, %s)
                ''', (user_id, badge_name))
            
            badge_id = cursor.lastrowid if cursor.rowcount > 0 else None
            conn.commit()
            return badge_id
            
        finally:
            cursor.close()
            conn.close()
    
    def get_user_badges(self, user_id):
        """Get all badges earned by user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_sqlite:
                cursor.execute('SELECT * FROM badges WHERE user_id = ? ORDER BY earned_at DESC', (user_id,))
            else:
                cursor.execute('SELECT * FROM badges WHERE user_id = %s ORDER BY earned_at DESC', (user_id,))
            
            rows = cursor.fetchall()
            badges = []
            
            for row in rows:
                columns = [desc[0] for desc in cursor.description]
                badges.append(dict(zip(columns, row)))
            
            return badges
            
        finally:
            cursor.close()
            conn.close()
    
    def get_user_scores(self, user_id):
        """Get user's quiz scores"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_sqlite:
                cursor.execute('''
                    SELECT * FROM quiz_completions 
                    WHERE user_id = ? 
                    ORDER BY completed_at DESC
                ''', (user_id,))
            else:
                cursor.execute('''
                    SELECT * FROM quiz_completions 
                    WHERE user_id = %s 
                    ORDER BY completed_at DESC
                ''', (user_id,))
            
            rows = cursor.fetchall()
            scores = []
            
            for row in rows:
                columns = [desc[0] for desc in cursor.description]
                scores.append(dict(zip(columns, row)))
            
            return scores
            
        finally:
            cursor.close()
            conn.close()
    
    # Feedback Methods
    def save_user_feedback(self, user_id, message):
        """Save user feedback"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_sqlite:
                cursor.execute('''
                    INSERT INTO user_feedback (user_id, message)
                    VALUES (?, ?)
                ''', (user_id, message))
            else:
                cursor.execute('''
                    INSERT INTO user_feedback (user_id, message)
                    VALUES (%s, %s)
                ''', (user_id, message))
            
            feedback_id = cursor.lastrowid
            conn.commit()
            return feedback_id
            
        finally:
            cursor.close()
            conn.close()
    
    # Leaderboard Methods
    def get_leaderboard(self, limit=10):
        """Get top users leaderboard"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if self.use_sqlite:
                cursor.execute('''
                    SELECT username, total_score, current_level 
                    FROM users 
                    ORDER BY total_score DESC, current_level DESC 
                    LIMIT ?
                ''', (limit,))
            else:
                cursor.execute('''
                    SELECT username, total_score, current_level 
                    FROM users 
                    ORDER BY total_score DESC, current_level DESC 
                    LIMIT %s
                ''', (limit,))
            
            rows = cursor.fetchall()
            leaderboard = []
            
            for i, row in enumerate(rows):
                columns = [desc[0] for desc in cursor.description]
                user_data = dict(zip(columns, row))
                user_data['rank'] = i + 1
                leaderboard.append(user_data)
            
            return leaderboard
            
        finally:
            cursor.close()
            conn.close()