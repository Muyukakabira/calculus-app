# CalcQuest - Gamified Calculus Learning App

A complete gamified math learning application designed for high school students to master calculus concepts through interactive levels, quizzes, and AI-powered feedback.

## 🎯 Features

### Frontend (HTML/CSS/JavaScript)
- **Interactive Learning Levels**: 5 progressive calculus levels from limits to integration techniques
- **Gamified Experience**: Points, badges, timers, and visual rewards
- **Child-Friendly Interface**: Modern, responsive design with animations
- **Real-time Feedback**: Instant feedback after each question
- **Progress Tracking**: Visual progress bars and achievement system
- **User Management**: Simple login/registration system

### Backend (Python Flask)
- **RESTful API**: Complete API for user management, quizzes, and progress tracking
- **Database Integration**: MySQL/SQLite support for data persistence
- **User Authentication**: Simple email-based user system
- **Quiz Management**: Dynamic question loading and answer validation
- **Badge System**: Automatic badge awarding based on performance
- **Feedback Collection**: User feedback submission system

### AI Integration (Hugging Face)
- **Intelligent Feedback**: AI-powered explanations using Hugging Face API
- **Educational Content**: Concept-specific explanations and study tips
- **Fallback System**: Template-based feedback when AI is unavailable

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- MySQL (optional - SQLite is used by default)
- Modern web browser

### Installation

1. **Clone or download the project files**

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up environment variables** (optional):
```bash
# For MySQL (optional)
export DB_HOST=localhost
export DB_USER=your_mysql_user
export DB_PASSWORD=your_mysql_password
export DB_NAME=calcquest_db

# For Hugging Face AI (optional)
export HUGGINGFACE_API_TOKEN=your_hf_token

# Use SQLite instead of MySQL (default)
export USE_SQLITE=True
```

4. **Run the backend server**:
```bash
python app.py
```

5. **Open the frontend**:
   - Open `index.html` in your web browser
   - Or serve it through a local web server

## 📁 Project Structure

```
calcquest/
├── index.html          # Main frontend interface
├── style.css           # Styling and animations
├── script.js           # Frontend JavaScript logic
├── app.py              # Flask backend server
├── database.py         # Database management
├── ai_feedback.py      # AI integration service
├── requirements.txt    # Python dependencies
├── schema.sql          # Database schema
├── todo.md             # Development checklist
└── README.md           # This file
```

## 🎮 How to Play

1. **Login**: Enter your username and email to start
2. **Choose Level**: Select from 5 calculus levels:
   - Level 1: Introduction to Limits
   - Level 2: Basic Derivatives
   - Level 3: Derivative Rules
   - Level 4: Basic Integrals
   - Level 5: Integration Techniques
3. **Take Quiz**: Answer 5 multiple-choice questions per level
4. **Get Feedback**: Receive AI-powered explanations for each answer
5. **Earn Rewards**: Collect points and badges based on performance
6. **Track Progress**: Monitor your learning journey and achievements

## 🏆 Badge System

- **Perfect Score**: Get 100% on any level
- **Level Master**: Score 80% or higher
- **Speed Demon**: Complete a level in under 3 minutes
- **Calculus Champion**: Complete Level 5 with 70%+ accuracy

## 🔧 Configuration

### Database Setup (MySQL)
If you want to use MySQL instead of SQLite:

1. Create a MySQL database:
```sql
CREATE DATABASE calcquest_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. Run the schema:
```bash
mysql -u your_user -p calcquest_db < schema.sql
```

3. Set environment variables:
```bash
export USE_SQLITE=False
export DB_HOST=localhost
export DB_USER=your_mysql_user
export DB_PASSWORD=your_mysql_password
export DB_NAME=calcquest_db
```

### AI Integration Setup
To enable AI-powered feedback:

1. Get a Hugging Face API token from [huggingface.co](https://huggingface.co)
2. Set the environment variable:
```bash
export HUGGINGFACE_API_TOKEN=your_token_here
```

## 🌐 API Endpoints

- `POST /api/users/login` - User login/registration
- `GET /api/users/<id>/progress` - Get user progress
- `GET /api/quiz/level/<level>` - Get quiz questions
- `POST /api/quiz/complete` - Submit quiz completion
- `POST /api/ai/feedback` - Get AI feedback
- `POST /api/feedback` - Submit user feedback
- `GET /api/leaderboard` - Get top users
- `GET /api/health` - Health check

## 🎨 Customization

### Adding New Questions
Edit the questions in `database.py` in the `_insert_sample_questions` method or add them directly to the database.

### Modifying Styling
Update `style.css` to change colors, animations, or layout.

### Extending Levels
Add new levels by:
1. Adding questions to the database
2. Updating the level grid in `index.html`
3. Adding level logic in `script.js`

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Error**:
   - Make sure SQLite is enabled (`USE_SQLITE=True`)
   - Or check MySQL credentials and server status

2. **AI Feedback Not Working**:
   - Check your Hugging Face API token
   - The app will fallback to template-based feedback

3. **CORS Issues**:
   - Make sure Flask-CORS is installed
   - Check that the API base URL in `script.js` matches your backend

4. **Frontend Not Loading**:
   - Serve the HTML file through a web server
   - Check browser console for JavaScript errors

## 🚀 Deployment

### Local Development
The app is ready to run locally with the default SQLite setup.

### Production Deployment
For production:

1. Use MySQL for better performance
2. Set up proper environment variables
3. Use a production WSGI server like Gunicorn:
```bash
pip install gunicorn
gunicorn app:app
```
4. Serve static files through a web server

## 📊 Technical Details

### Database Schema
- **users**: User accounts and progress
- **quiz_questions**: Calculus questions and answers
- **quiz_completions**: Quiz attempt records
- **quiz_answers**: Individual question responses
- **badges**: User achievements
- **user_feedback**: User suggestions and comments

### Frontend Architecture
- **Vanilla JavaScript**: No frameworks for simplicity
- **CSS Grid/Flexbox**: Responsive layout
- **CSS Animations**: Smooth transitions and feedback
- **Local Storage**: Progress persistence when offline

### Backend Architecture
- **Flask**: Lightweight Python web framework
- **SQLite/MySQL**: Flexible database options
- **RESTful Design**: Clean API endpoints
- **Error Handling**: Comprehensive error responses

## 🧮 Calculus Content

### Level 1: Introduction to Limits
- Direct substitution
- Limits at infinity
- Limit vs function value
- Trigonometric limits
- Indeterminate forms

### Level 2: Basic Derivatives
- Power rule
- Derivative of constants
- Linear functions
- Trigonometric functions
- Exponential functions

### Level 3: Derivative Rules
- Product rule
- Chain rule
- Quotient rule
- Logarithmic differentiation
- Advanced applications

### Level 4: Basic Integrals
- Power rule for integration
- Trigonometric integrals
- Exponential integrals
- Logarithmic integrals
- Polynomial integration

### Level 5: Integration Techniques
- Integration by substitution
- Integration by parts
- Trigonometric integration
- Partial fractions
- Advanced techniques

## 🎯 Learning Objectives

By completing CalcQuest, students will:
- Master fundamental calculus concepts
- Develop problem-solving skills
- Build confidence in mathematics
- Experience gamified learning
- Receive personalized feedback
- Track their progress effectively

## 🤝 Contributing

To contribute to CalcQuest:
1. Fork the repository
2. Create a feature branch
3. Add new questions or features
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is created for educational purposes. Feel free to use and modify for learning and teaching calculus.

## 🙏 Acknowledgments

- Calculus questions inspired by standard high school curriculum
- AI integration powered by Hugging Face
- Modern web design principles for engaging UX
- Gamification techniques for enhanced learning

---

**CalcQuest** - Making Calculus Fun and Accessible! 🎓✨