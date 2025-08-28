-- CalcQuest Database Schema
-- MySQL database schema for the gamified math learning app

-- Create database (run this first)
-- CREATE DATABASE calcquest_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
-- USE calcquest_db;

-- Users table - stores user account information
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    total_score INT DEFAULT 0,
    current_level INT DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- Indexes for performance
    INDEX idx_email (email),
    INDEX idx_total_score (total_score DESC),
    INDEX idx_current_level (current_level)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Quiz questions table - stores all calculus questions
CREATE TABLE IF NOT EXISTS quiz_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    level INT NOT NULL,
    question TEXT NOT NULL,
    options JSON NOT NULL,
    correct_answer INT NOT NULL,
    concept VARCHAR(200) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Indexes for performance
    INDEX idx_level (level),
    INDEX idx_concept (concept)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Quiz completions table - tracks when users complete quizzes
CREATE TABLE IF NOT EXISTS quiz_completions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    level INT NOT NULL,
    score INT NOT NULL,
    accuracy DECIMAL(5,2) DEFAULT 0.00,
    time_spent INT DEFAULT 0, -- in seconds
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign key constraints
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    
    -- Indexes for performance
    INDEX idx_user_level (user_id, level),
    INDEX idx_completed_at (completed_at DESC),
    INDEX idx_score (score DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Quiz answers table - stores individual question answers
CREATE TABLE IF NOT EXISTS quiz_answers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    completion_id INT NOT NULL,
    question_id INT NOT NULL,
    selected_answer INT NULL, -- NULL if no answer selected (timeout)
    is_correct BOOLEAN NOT NULL,
    points INT DEFAULT 0,
    time_spent INT DEFAULT 0, -- in seconds
    
    -- Foreign key constraints
    FOREIGN KEY (completion_id) REFERENCES quiz_completions(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES quiz_questions(id),
    
    -- Indexes for performance
    INDEX idx_completion_id (completion_id),
    INDEX idx_question_id (question_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Badges table - tracks user achievements
CREATE TABLE IF NOT EXISTS badges (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    badge_name VARCHAR(100) NOT NULL,
    earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign key constraints
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    
    -- Unique constraint to prevent duplicate badges
    UNIQUE KEY unique_user_badge (user_id, badge_name),
    
    -- Indexes for performance
    INDEX idx_user_id (user_id),
    INDEX idx_badge_name (badge_name),
    INDEX idx_earned_at (earned_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- User feedback table - stores user suggestions and feedback
CREATE TABLE IF NOT EXISTS user_feedback (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    message TEXT NOT NULL,
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status ENUM('new', 'reviewed', 'resolved') DEFAULT 'new',
    
    -- Foreign key constraints
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    
    -- Indexes for performance
    INDEX idx_user_id (user_id),
    INDEX idx_submitted_at (submitted_at DESC),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insert sample calculus questions
INSERT INTO quiz_questions (level, question, options, correct_answer, concept) VALUES

-- Level 1: Introduction to Limits
(1, 'What is the limit of f(x) = 3x + 2 as x approaches 4?', 
 '["10", "12", "14", "16"]', 2, 'Direct substitution in limits'),

(1, 'What does lim(x→∞) 1/x equal?', 
 '["0", "1", "∞", "undefined"]', 0, 'Limits at infinity'),

(1, 'If lim(x→2) f(x) = 5, what can we say about f(2)?', 
 '["f(2) = 5", "f(2) may not exist", "f(2) > 5", "f(2) < 5"]', 1, 'Limit vs function value'),

(1, 'What is lim(x→0) sin(x)/x?', 
 '["0", "1", "∞", "undefined"]', 1, 'Important trigonometric limit'),

(1, 'The limit lim(x→3) (x²-9)/(x-3) equals:', 
 '["0", "3", "6", "9"]', 2, 'Limits with indeterminate forms'),

-- Level 2: Basic Derivatives
(2, 'What is the derivative of f(x) = x³?', 
 '["x²", "3x²", "3x³", "x³/3"]', 1, 'Power rule'),

(2, 'If f(x) = 5x + 7, what is f\'(x)?', 
 '["5", "7", "5x", "12"]', 0, 'Derivative of linear functions'),

(2, 'The derivative of a constant is:', 
 '["1", "0", "the constant itself", "undefined"]', 1, 'Derivative of constants'),

(2, 'What is d/dx(sin(x))?', 
 '["-cos(x)", "cos(x)", "-sin(x)", "sin(x)"]', 1, 'Derivative of sine function'),

(2, 'If f(x) = e^x, then f\'(x) = ?', 
 '["e^x", "xe^(x-1)", "e", "1"]', 0, 'Derivative of exponential function'),

-- Level 3: Derivative Rules
(3, 'Using the product rule, what is d/dx[x²·sin(x)]?', 
 '["2x·sin(x)", "x²·cos(x)", "2x·sin(x) + x²·cos(x)", "2x·cos(x) + x²·sin(x)"]', 2, 'Product rule'),

(3, 'What is the derivative of f(x) = (3x + 1)⁵?', 
 '["5(3x + 1)⁴", "15(3x + 1)⁴", "3(3x + 1)⁴", "(3x + 1)⁴"]', 1, 'Chain rule'),

(3, 'Using the quotient rule, d/dx[x/(x+1)] = ?', 
 '["1/(x+1)²", "1/(x+1)", "x/(x+1)²", "1"]', 0, 'Quotient rule'),

(3, 'What is d/dx[ln(x²)]?', 
 '["1/x²", "2/x", "2x", "1/x"]', 1, 'Chain rule with logarithms'),

(3, 'If y = x^x, then dy/dx = ?', 
 '["x^x", "x^x(1 + ln(x))", "x^(x-1)", "x^x·ln(x)"]', 1, 'Logarithmic differentiation'),

-- Level 4: Basic Integrals
(4, 'What is ∫x² dx?', 
 '["x³/3 + C", "x³ + C", "2x + C", "x²/2 + C"]', 0, 'Power rule for integration'),

(4, '∫sin(x) dx = ?', 
 '["cos(x) + C", "-cos(x) + C", "sin(x) + C", "-sin(x) + C"]', 1, 'Integration of sine function'),

(4, 'What is ∫1/x dx?', 
 '["x²/2 + C", "ln|x| + C", "1/x² + C", "x + C"]', 1, 'Integration of 1/x'),

(4, '∫e^x dx = ?', 
 '["e^x + C", "xe^x + C", "e^x/x + C", "x·e^x + C"]', 0, 'Integration of exponential function'),

(4, 'What is ∫(3x² + 2x + 1) dx?', 
 '["x³ + x² + x + C", "6x + 2 + C", "3x³ + 2x² + x + C", "x³ + x² + x"]', 0, 'Integration of polynomials'),

-- Level 5: Integration Techniques
(5, 'Using substitution, ∫2x(x² + 1)³ dx = ?', 
 '["(x² + 1)⁴/4 + C", "(x² + 1)⁴/2 + C", "2(x² + 1)⁴ + C", "(x² + 1)³ + C"]', 0, 'Integration by substitution'),

(5, '∫x·e^x dx using integration by parts = ?', 
 '["e^x + C", "x·e^x - e^x + C", "x·e^x + C", "e^x(x + 1) + C"]', 1, 'Integration by parts'),

(5, 'What is ∫1/(x² + 1) dx?', 
 '["ln(x² + 1) + C", "arctan(x) + C", "1/(x² + 1) + C", "x/(x² + 1) + C"]', 1, 'Integration of inverse trigonometric functions'),

(5, '∫sin²(x) dx = ?', 
 '["x/2 - sin(2x)/4 + C", "-cos²(x) + C", "sin(x) + C", "x - sin(2x)/2 + C"]', 0, 'Trigonometric integration'),

(5, 'Using partial fractions, ∫1/((x-1)(x+2)) dx = ?', 
 '["ln|x-1| - ln|x+2| + C", "(1/3)ln|x-1| - (1/3)ln|x+2| + C", "(1/3)ln|(x-1)/(x+2)| + C", "ln|(x-1)/(x+2)| + C"]', 2, 'Partial fraction decomposition');

-- Create a user for testing (optional)
-- INSERT INTO users (username, email) VALUES ('TestUser', 'test@calcquest.com');

-- Create indexes for better performance (if not already created above)
-- Additional indexes can be added based on query patterns

-- Views for common queries (optional)
CREATE OR REPLACE VIEW user_progress AS
SELECT 
    u.id,
    u.username,
    u.email,
    u.total_score,
    u.current_level,
    COUNT(DISTINCT qc.level) as levels_completed,
    AVG(qc.accuracy) as avg_accuracy,
    COUNT(b.id) as total_badges
FROM users u
LEFT JOIN quiz_completions qc ON u.id = qc.user_id
LEFT JOIN badges b ON u.id = b.user_id
GROUP BY u.id, u.username, u.email, u.total_score, u.current_level;

-- View for leaderboard
CREATE OR REPLACE VIEW leaderboard AS
SELECT 
    username,
    total_score,
    current_level,
    ROW_NUMBER() OVER (ORDER BY total_score DESC, current_level DESC) as rank
FROM users
WHERE total_score > 0
ORDER BY total_score DESC, current_level DESC;