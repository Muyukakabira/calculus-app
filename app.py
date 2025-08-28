# CalcQuest Backend - Flask Application
# Main Flask application with all API endpoints

from flask import Flask, request, jsonify # type: ignore
from flask_cors import CORS # type: ignore
from datetime import datetime
import os
from database import DatabaseManager
from ai_feedback import AIFeedbackService

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Initialize services
db_manager = DatabaseManager()
ai_service = AIFeedbackService()

# Initialize database tables
db_manager.init_database()

@app.route('/api/users/login', methods=['POST'])
def user_login():
    """
    Handle user login/registration
    Creates new user if doesn't exist, returns existing user if found
    """
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        
        if not username or not email:
            return jsonify({
                'success': False,
                'message': 'Username and email are required'
            }), 400
        
        # Check if user exists
        user = db_manager.get_user_by_email(email)
        
        if not user:
            # Create new user
            user_id = db_manager.create_user(username, email)
            user = {
                'id': user_id,
                'username': username,
                'email': email,
                'total_score': 0,
                'current_level': 1,
                'created_at': datetime.now().isoformat()
            }
        
        return jsonify({
            'success': True,
            'user': user,
            'message': 'Login successful'
        })
        
    except Exception as e:
        print(f"Login error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Login failed'
        }), 500

@app.route('/api/users/<int:user_id>/progress', methods=['GET'])
def get_user_progress(user_id):
    """
    Get user's learning progress including scores, badges, and current level
    """
    try:
        user = db_manager.get_user_by_id(user_id)
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        # Get user's scores and badges
        scores = db_manager.get_user_scores(user_id)
        badges = db_manager.get_user_badges(user_id)
        
        return jsonify({
            'success': True,
            'current_level': user.get('current_level', 1),
            'total_score': user.get('total_score', 0),
            'scores': scores,
            'badges': badges
        })
        
    except Exception as e:
        print(f"Progress error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to load progress'
        }), 500

@app.route('/api/quiz/level/<int:level>', methods=['GET'])
def get_quiz_questions(level):
    """
    Get quiz questions for a specific level
    Returns 5 calculus questions with multiple choice options
    """
    try:
        if level < 1 or level > 5:
            return jsonify({
                'success': False,
                'message': 'Invalid level'
            }), 400
        
        questions = db_manager.get_quiz_questions(level)
        
        return jsonify({
            'success': True,
            'questions': questions,
            'level': level
        })
        
    except Exception as e:
        print(f"Quiz questions error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to load quiz questions'
        }), 500

@app.route('/api/quiz/complete', methods=['POST'])
def complete_quiz():
    """
    Handle quiz completion - save scores and award badges
    """
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        level = data.get('level')
        score = data.get('score')
        accuracy = data.get('accuracy')
        time_spent = data.get('time_spent')
        answers = data.get('answers', [])
        
        if not all([user_id, level, score is not None]):
            return jsonify({
                'success': False,
                'message': 'Missing required fields'
            }), 400
        
        # Save quiz completion
        completion_id = db_manager.save_quiz_completion(
            user_id, level, score, accuracy, time_spent
        )
        
        # Save individual answers
        for answer in answers:
            db_manager.save_quiz_answer(
                completion_id, 
                answer.get('questionId'),
                answer.get('selectedAnswer'),
                answer.get('isCorrect'),
                answer.get('points'),
                answer.get('timeSpent')
            )
        
        # Update user's total score and level
        db_manager.update_user_progress(user_id, score, level)
        
        # Award badges based on performance
        new_badges = []
        if accuracy == 100:
            badge_id = db_manager.award_badge(user_id, 'Perfect Score')
            if badge_id:
                new_badges.append('Perfect Score')
        
        if accuracy >= 80:
            badge_id = db_manager.award_badge(user_id, 'Level Master')
            if badge_id:
                new_badges.append('Level Master')
        
        if time_spent < 180:  # Less than 3 minutes
            badge_id = db_manager.award_badge(user_id, 'Speed Demon')
            if badge_id:
                new_badges.append('Speed Demon')
        
        if level == 5 and accuracy >= 70:
            badge_id = db_manager.award_badge(user_id, 'Calculus Champion')
            if badge_id:
                new_badges.append('Calculus Champion')
        
        return jsonify({
            'success': True,
            'completion_id': completion_id,
            'new_badges': new_badges,
            'message': 'Quiz completed successfully'
        })
        
    except Exception as e:
        print(f"Quiz completion error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to save quiz completion'
        }), 500

@app.route('/api/ai/feedback', methods=['POST'])
def get_ai_feedback():
    """
    Get AI-powered feedback for quiz answers using Hugging Face API
    """
    try:
        data = request.get_json()
        question = data.get('question')
        correct_answer = data.get('correct_answer')
        user_answer = data.get('user_answer')
        concept = data.get('concept')
        is_correct = data.get('is_correct')
        
        if not all([question, correct_answer, concept]):
            return jsonify({
                'success': False,
                'message': 'Missing required fields'
            }), 400
        
        # Get AI feedback
        feedback = ai_service.get_feedback(
            question, correct_answer, user_answer, concept, is_correct
        )
        
        return jsonify({
            'success': True,
            'feedback': feedback
        })
        
    except Exception as e:
        print(f"AI feedback error: {str(e)}")
        # Fallback to default feedback if AI service fails
        if data.get('is_correct'):
            feedback = f"Excellent! You correctly understood {data.get('concept')}. Keep up the great work!"
        else:
            feedback = f"Let's review {data.get('concept')}. The correct answer is '{data.get('correct_answer')}'. This concept is fundamental to calculus."
        
        return jsonify({
            'success': True,
            'feedback': feedback
        })

@app.route('/api/feedback', methods=['POST'])
def submit_user_feedback():
    """
    Handle user feedback submission
    """
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        message = data.get('message', '').strip()
        
        if not user_id or not message:
            return jsonify({
                'success': False,
                'message': 'User ID and message are required'
            }), 400
        
        # Save feedback to database
        feedback_id = db_manager.save_user_feedback(user_id, message)
        
        return jsonify({
            'success': True,
            'feedback_id': feedback_id,
            'message': 'Feedback submitted successfully'
        })
        
    except Exception as e:
        print(f"Feedback submission error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to submit feedback'
        }), 500

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    """
    Get top users leaderboard (optional feature)
    """
    try:
        limit = request.args.get('limit', 10, type=int)
        leaderboard = db_manager.get_leaderboard(limit)
        
        return jsonify({
            'success': True,
            'leaderboard': leaderboard
        })
        
    except Exception as e:
        print(f"Leaderboard error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to load leaderboard'
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Health check endpoint
    """
    return jsonify({
        'success': True,
        'message': 'CalcQuest API is running',
        'timestamp': datetime.now().isoformat()
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'message': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'message': 'Internal server error'
    }), 500

if __name__ == '__main__':
    # Run the Flask application
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    print("🚀 Starting CalcQuest Backend Server...")
    print(f"📍 Server will run on http://localhost:{port}")
    print(f"🔧 Debug mode: {debug}")
    print("📚 Available endpoints:")
    print("   POST /api/users/login - User login/registration")
    print("   GET  /api/users/<id>/progress - Get user progress")
    print("   GET  /api/quiz/level/<level> - Get quiz questions")
    print("   POST /api/quiz/complete - Complete quiz")
    print("   POST /api/ai/feedback - Get AI feedback")
    print("   POST /api/feedback - Submit user feedback")
    print("   GET  /api/leaderboard - Get leaderboard")
    print("   GET  /api/health - Health check")
    
    app.run(host='0.0.0.0', port=port, debug=debug)