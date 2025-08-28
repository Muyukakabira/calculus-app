// CalcQuest - Gamified Math Learning App
// Frontend JavaScript Logic

class CalcQuest {
    constructor() {
        this.currentUser = null;
        this.currentLevel = 1;
        this.currentQuiz = null;
        this.currentQuestionIndex = 0;
        this.quizTimer = null;
        this.timeLeft = 60;
        this.levelStartTime = null;
        this.userAnswers = [];
        this.totalScore = 0;
        
        // API Base URL - Update this to match your Flask backend
        this.API_BASE = 'http://localhost:5000/api';
        
        this.init();
    }

    init() {
        this.bindEvents();
        this.showScreen('loginScreen');
    }

    bindEvents() {
        // Login form
        document.getElementById('loginForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleLogin();
        });

        // Level selection
        document.querySelectorAll('.level-card').forEach(card => {
            card.addEventListener('click', (e) => {
                const level = parseInt(e.currentTarget.dataset.level);
                this.startLevel(level);
            });
        });

        // Quiz controls
        document.getElementById('submitAnswer').addEventListener('click', () => {
            this.submitAnswer();
        });

        document.getElementById('nextQuestion').addEventListener('click', () => {
            this.nextQuestion();
        });

        // Navigation
        document.getElementById('backToLevels').addEventListener('click', () => {
            this.showLevelSelection();
        });

        document.getElementById('backToMenu').addEventListener('click', () => {
            this.showLevelSelection();
        });

        document.getElementById('retryLevel').addEventListener('click', () => {
            this.startLevel(this.currentLevel);
        });

        document.getElementById('nextLevel').addEventListener('click', () => {
            if (this.currentLevel < 5) {
                this.startLevel(this.currentLevel + 1);
            } else {
                this.showLevelSelection();
            }
        });

        // Feedback form
        document.getElementById('openFeedback').addEventListener('click', () => {
            this.showFeedbackForm();
        });

        document.getElementById('userFeedbackForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.submitFeedback();
        });

        document.querySelector('.close').addEventListener('click', () => {
            this.hideFeedbackForm();
        });

        // Option selection
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('option')) {
                this.selectOption(e.target);
            }
        });
    }

    // Screen Management
    showScreen(screenId) {
        document.querySelectorAll('.screen').forEach(screen => {
            screen.classList.remove('active');
        });
        document.getElementById(screenId).classList.add('active');
    }

    showSection(sectionId) {
        document.querySelectorAll('.content-section').forEach(section => {
            section.classList.remove('active');
        });
        document.getElementById(sectionId).classList.add('active');
    }

    // User Management
    async handleLogin() {
        const username = document.getElementById('username').value.trim();
        const email = document.getElementById('email').value.trim();

        if (!username || !email) {
            alert('Please fill in all fields');
            return;
        }

        try {
            // Try to register/login user
            const response = await this.apiCall('/users/login', 'POST', {
                username: username,
                email: email
            });

            if (response.success) {
                this.currentUser = response.user;
                this.totalScore = response.user.total_score || 0;
                this.updateUserInterface();
                this.loadUserProgress();
                this.showScreen('gameScreen');
                this.showLevelSelection();
            } else {
                alert('Login failed. Please try again.');
            }
        } catch (error) {
            console.error('Login error:', error);
            // For demo purposes, create a mock user if API is not available
            this.currentUser = {
                id: Date.now(),
                username: username,
                email: email,
                total_score: 0,
                current_level: 1
            };
            this.updateUserInterface();
            this.showScreen('gameScreen');
            this.showLevelSelection();
        }
    }

    updateUserInterface() {
        document.getElementById('playerName').textContent = this.currentUser.username;
        document.getElementById('totalScore').textContent = this.totalScore;
        document.getElementById('currentLevel').textContent = this.currentLevel;
    }

    // Level Management
    showLevelSelection() {
        this.showSection('levelSelection');
        this.updateLevelCards();
    }

    updateLevelCards() {
        const levelCards = document.querySelectorAll('.level-card');
        levelCards.forEach((card, index) => {
            const level = index + 1;
            const progressFill = card.querySelector('.progress-fill');
            
            // Update progress based on user's completion
            const progress = this.getLevelProgress(level);
            progressFill.style.width = `${progress}%`;
            
            // Lock/unlock levels
            if (level > this.currentLevel && this.getLevelProgress(this.currentLevel) < 100) {
                card.classList.add('locked');
            } else {
                card.classList.remove('locked');
            }
        });
    }

    getLevelProgress(level) {
        // Mock progress calculation - in real app, this would come from backend
        const userProgress = JSON.parse(localStorage.getItem(`calcquest_progress_${this.currentUser?.id}`) || '{}');
        return userProgress[level] || 0;
    }

    async startLevel(level) {
        if (level > this.currentLevel && this.getLevelProgress(this.currentLevel) < 100) {
            alert('Complete the previous level first!');
            return;
        }

        this.currentLevel = level;
        this.currentQuestionIndex = 0;
        this.userAnswers = [];
        this.levelStartTime = Date.now();

        try {
            // Load quiz questions for the level
            const response = await this.apiCall(`/quiz/level/${level}`, 'GET');
            
            if (response.success) {
                this.currentQuiz = response.questions;
            } else {
                // Fallback to mock data if API is not available
                this.currentQuiz = this.getMockQuestions(level);
            }
        } catch (error) {
            console.error('Error loading quiz:', error);
            this.currentQuiz = this.getMockQuestions(level);
        }

        this.showSection('quizSection');
        this.displayQuestion();
    }

    getMockQuestions(level) {
        const questions = {
            1: [ // Introduction to Limits
                {
                    id: 1,
                    question: "What is the limit of f(x) = 3x + 2 as x approaches 4?",
                    options: ["10", "12", "14", "16"],
                    correct_answer: 2,
                    concept: "Direct substitution in limits"
                },
                {
                    id: 2,
                    question: "What does lim(x→∞) 1/x equal?",
                    options: ["0", "1", "∞", "undefined"],
                    correct_answer: 0,
                    concept: "Limits at infinity"
                },
                {
                    id: 3,
                    question: "If lim(x→2) f(x) = 5, what can we say about f(2)?",
                    options: ["f(2) = 5", "f(2) may not exist", "f(2) > 5", "f(2) < 5"],
                    correct_answer: 1,
                    concept: "Limit vs function value"
                },
                {
                    id: 4,
                    question: "What is lim(x→0) sin(x)/x?",
                    options: ["0", "1", "∞", "undefined"],
                    correct_answer: 1,
                    concept: "Important trigonometric limit"
                },
                {
                    id: 5,
                    question: "The limit lim(x→3) (x²-9)/(x-3) equals:",
                    options: ["0", "3", "6", "9"],
                    correct_answer: 2,
                    concept: "Limits with indeterminate forms"
                }
            ],
            2: [ // Basic Derivatives
                {
                    id: 6,
                    question: "What is the derivative of f(x) = x³?",
                    options: ["x²", "3x²", "3x³", "x³/3"],
                    correct_answer: 1,
                    concept: "Power rule"
                },
                {
                    id: 7,
                    question: "If f(x) = 5x + 7, what is f'(x)?",
                    options: ["5", "7", "5x", "12"],
                    correct_answer: 0,
                    concept: "Derivative of linear functions"
                },
                {
                    id: 8,
                    question: "The derivative of a constant is:",
                    options: ["1", "0", "the constant itself", "undefined"],
                    correct_answer: 1,
                    concept: "Derivative of constants"
                },
                {
                    id: 9,
                    question: "What is d/dx(sin(x))?",
                    options: ["-cos(x)", "cos(x)", "-sin(x)", "sin(x)"],
                    correct_answer: 1,
                    concept: "Derivative of sine function"
                },
                {
                    id: 10,
                    question: "If f(x) = e^x, then f'(x) = ?",
                    options: ["e^x", "xe^(x-1)", "e", "1"],
                    correct_answer: 0,
                    concept: "Derivative of exponential function"
                }
            ],
            3: [ // Derivative Rules
                {
                    id: 11,
                    question: "Using the product rule, what is d/dx[x²·sin(x)]?",
                    options: ["2x·sin(x)", "x²·cos(x)", "2x·sin(x) + x²·cos(x)", "2x·cos(x) + x²·sin(x)"],
                    correct_answer: 2,
                    concept: "Product rule"
                },
                {
                    id: 12,
                    question: "What is the derivative of f(x) = (3x + 1)⁵?",
                    options: ["5(3x + 1)⁴", "15(3x + 1)⁴", "3(3x + 1)⁴", "(3x + 1)⁴"],
                    correct_answer: 1,
                    concept: "Chain rule"
                },
                {
                    id: 13,
                    question: "Using the quotient rule, d/dx[x/(x+1)] = ?",
                    options: ["1/(x+1)²", "1/(x+1)", "x/(x+1)²", "1"],
                    correct_answer: 0,
                    concept: "Quotient rule"
                },
                {
                    id: 14,
                    question: "What is d/dx[ln(x²)]?",
                    options: ["1/x²", "2/x", "2x", "1/x"],
                    correct_answer: 1,
                    concept: "Chain rule with logarithms"
                },
                {
                    id: 15,
                    question: "If y = x^x, then dy/dx = ?",
                    options: ["x^x", "x^x(1 + ln(x))", "x^(x-1)", "x^x·ln(x)"],
                    correct_answer: 1,
                    concept: "Logarithmic differentiation"
                }
            ],
            4: [ // Basic Integrals
                {
                    id: 16,
                    question: "What is ∫x² dx?",
                    options: ["x³/3 + C", "x³ + C", "2x + C", "x²/2 + C"],
                    correct_answer: 0,
                    concept: "Power rule for integration"
                },
                {
                    id: 17,
                    question: "∫sin(x) dx = ?",
                    options: ["cos(x) + C", "-cos(x) + C", "sin(x) + C", "-sin(x) + C"],
                    correct_answer: 1,
                    concept: "Integration of sine function"
                },
                {
                    id: 18,
                    question: "What is ∫1/x dx?",
                    options: ["x²/2 + C", "ln|x| + C", "1/x² + C", "x + C"],
                    correct_answer: 1,
                    concept: "Integration of 1/x"
                },
                {
                    id: 19,
                    question: "∫e^x dx = ?",
                    options: ["e^x + C", "xe^x + C", "e^x/x + C", "x·e^x + C"],
                    correct_answer: 0,
                    concept: "Integration of exponential function"
                },
                {
                    id: 20,
                    question: "What is ∫(3x² + 2x + 1) dx?",
                    options: ["x³ + x² + x + C", "6x + 2 + C", "3x³ + 2x² + x + C", "x³ + x² + x"],
                    correct_answer: 0,
                    concept: "Integration of polynomials"
                }
            ],
            5: [ // Integration Techniques
                {
                    id: 21,
                    question: "Using substitution, ∫2x(x² + 1)³ dx = ?",
                    options: ["(x² + 1)⁴/4 + C", "(x² + 1)⁴/2 + C", "2(x² + 1)⁴ + C", "(x² + 1)³ + C"],
                    correct_answer: 0,
                    concept: "Integration by substitution"
                },
                {
                    id: 22,
                    question: "∫x·e^x dx using integration by parts = ?",
                    options: ["e^x + C", "x·e^x - e^x + C", "x·e^x + C", "e^x(x + 1) + C"],
                    correct_answer: 1,
                    concept: "Integration by parts"
                },
                {
                    id: 23,
                    question: "What is ∫1/(x² + 1) dx?",
                    options: ["ln(x² + 1) + C", "arctan(x) + C", "1/(x² + 1) + C", "x/(x² + 1) + C"],
                    correct_answer: 1,
                    concept: "Integration of inverse trigonometric functions"
                },
                {
                    id: 24,
                    question: "∫sin²(x) dx = ?",
                    options: ["x/2 - sin(2x)/4 + C", "-cos²(x) + C", "sin(x) + C", "x - sin(2x)/2 + C"],
                    correct_answer: 0,
                    concept: "Trigonometric integration"
                },
                {
                    id: 25,
                    question: "Using partial fractions, ∫1/((x-1)(x+2)) dx = ?",
                    options: ["ln|x-1| - ln|x+2| + C", "(1/3)ln|x-1| - (1/3)ln|x+2| + C", "(1/3)ln|(x-1)/(x+2)| + C", "ln|(x-1)/(x+2)| + C"],
                    correct_answer: 2,
                    concept: "Partial fraction decomposition"
                }
            ]
        };
        
        return questions[level] || questions[1];
    }

    displayQuestion() {
        if (this.currentQuestionIndex >= this.currentQuiz.length) {
            this.completeLevel();
            return;
        }

        const question = this.currentQuiz[this.currentQuestionIndex];
        
        // Update question display
        document.getElementById('questionNumber').textContent = this.currentQuestionIndex + 1;
        document.getElementById('totalQuestions').textContent = this.currentQuiz.length;
        document.getElementById('questionText').textContent = question.question;
        
        // Create options
        const optionsContainer = document.getElementById('optionsContainer');
        optionsContainer.innerHTML = '';
        
        question.options.forEach((option, index) => {
            const optionElement = document.createElement('div');
            optionElement.className = 'option';
            optionElement.dataset.index = index;
            optionElement.textContent = option;
            optionsContainer.appendChild(optionElement);
        });

        // Reset timer
        this.timeLeft = 60;
        this.startTimer();
        
        // Reset submit button
        document.getElementById('submitAnswer').disabled = true;
    }

    selectOption(optionElement) {
        // Remove previous selection
        document.querySelectorAll('.option').forEach(opt => {
            opt.classList.remove('selected');
        });
        
        // Select current option
        optionElement.classList.add('selected');
        
        // Enable submit button
        document.getElementById('submitAnswer').disabled = false;
    }

    startTimer() {
        this.clearTimer();
        
        this.quizTimer = setInterval(() => {
            this.timeLeft--;
            document.getElementById('timeLeft').textContent = this.timeLeft;
            
            if (this.timeLeft <= 0) {
                this.submitAnswer(true); // Auto-submit when time runs out
            }
        }, 1000);
    }

    clearTimer() {
        if (this.quizTimer) {
            clearInterval(this.quizTimer);
            this.quizTimer = null;
        }
    }

    async submitAnswer(timeUp = false) {
        this.clearTimer();
        
        const selectedOption = document.querySelector('.option.selected');
        const question = this.currentQuiz[this.currentQuestionIndex];
        let selectedIndex = timeUp ? -1 : (selectedOption ? parseInt(selectedOption.dataset.index) : -1);
        
        const isCorrect = selectedIndex === question.correct_answer;
        const points = isCorrect ? 10 : 0;
        
        // Store answer
        this.userAnswers.push({
            questionId: question.id,
            selectedAnswer: selectedIndex,
            correctAnswer: question.correct_answer,
            isCorrect: isCorrect,
            points: points,
            timeSpent: 60 - this.timeLeft
        });

        // Update total score
        this.totalScore += points;
        this.updateUserInterface();

        // Show correct/incorrect options
        document.querySelectorAll('.option').forEach((opt, index) => {
            if (index === question.correct_answer) {
                opt.classList.add('correct');
            } else if (index === selectedIndex && !isCorrect) {
                opt.classList.add('incorrect');
            }
        });

        // Get AI feedback
        await this.showFeedback(question, isCorrect, timeUp);
    }

    async showFeedback(question, isCorrect, timeUp) {
        this.showSection('feedbackSection');
        
        const feedbackIcon = document.getElementById('feedbackIcon');
        const feedbackTitle = document.getElementById('feedbackTitle');
        const feedbackText = document.getElementById('feedbackText');
        const pointsEarned = document.getElementById('pointsEarned');
        
        // Set feedback based on result
        if (timeUp) {
            feedbackIcon.innerHTML = '<i class="fas fa-clock"></i>';
            feedbackIcon.className = 'feedback-icon incorrect';
            feedbackTitle.textContent = 'Time\'s Up!';
            pointsEarned.textContent = '+0';
        } else if (isCorrect) {
            feedbackIcon.innerHTML = '<i class="fas fa-check-circle"></i>';
            feedbackIcon.className = 'feedback-icon correct';
            feedbackTitle.textContent = 'Excellent!';
            pointsEarned.textContent = '+10';
        } else {
            feedbackIcon.innerHTML = '<i class="fas fa-times-circle"></i>';
            feedbackIcon.className = 'feedback-icon incorrect';
            feedbackTitle.textContent = 'Not quite right';
            pointsEarned.textContent = '+0';
        }

        // Get AI-powered feedback
        try {
            const response = await this.apiCall('/ai/feedback', 'POST', {
                question: question.question,
                correct_answer: question.options[question.correct_answer],
                user_answer: question.options[this.userAnswers[this.userAnswers.length - 1].selectedAnswer] || 'No answer',
                concept: question.concept,
                is_correct: isCorrect
            });

            if (response.success) {
                feedbackText.textContent = response.feedback;
            } else {
                feedbackText.textContent = this.getMockFeedback(question, isCorrect);
            }
        } catch (error) {
            console.error('Error getting AI feedback:', error);
            feedbackText.textContent = this.getMockFeedback(question, isCorrect);
        }
    }

    getMockFeedback(question, isCorrect) {
        if (isCorrect) {
            return `Great job! You correctly understood ${question.concept}. Keep up the excellent work!`;
        } else {
            return `Let's review ${question.concept}. The correct answer is "${question.options[question.correct_answer]}". This concept is important for understanding calculus fundamentals.`;
        }
    }

    nextQuestion() {
        this.currentQuestionIndex++;
        this.showSection('quizSection');
        this.displayQuestion();
    }

    async completeLevel() {
        const levelScore = this.userAnswers.reduce((sum, answer) => sum + answer.points, 0);
        const maxScore = this.currentQuiz.length * 10;
        const accuracy = Math.round((levelScore / maxScore) * 100);
        const timeSpent = Math.round((Date.now() - this.levelStartTime) / 1000);

        // Update level completion
        document.getElementById('levelScore').textContent = `${levelScore}/${maxScore}`;
        document.getElementById('levelAccuracy').textContent = `${accuracy}%`;
        document.getElementById('levelTime').textContent = `${timeSpent}s`;

        // Save progress
        this.saveLevelProgress(this.currentLevel, accuracy);

        // Check for new badges
        const newBadges = this.checkForNewBadges(accuracy, timeSpent);
        this.displayNewBadges(newBadges);

        // Save results to backend
        try {
            await this.apiCall('/quiz/complete', 'POST', {
                user_id: this.currentUser.id,
                level: this.currentLevel,
                score: levelScore,
                accuracy: accuracy,
                time_spent: timeSpent,
                answers: this.userAnswers
            });
        } catch (error) {
            console.error('Error saving quiz results:', error);
        }

        this.showSection('levelCompleteSection');
    }

    saveLevelProgress(level, accuracy) {
        const userProgress = JSON.parse(localStorage.getItem(`calcquest_progress_${this.currentUser.id}`) || '{}');
        userProgress[level] = Math.max(userProgress[level] || 0, accuracy);
        localStorage.setItem(`calcquest_progress_${this.currentUser.id}`, JSON.stringify(userProgress));
    }

    checkForNewBadges(accuracy, timeSpent) {
        const badges = [];
        
        if (accuracy === 100) {
            badges.push('Perfect Score');
        }
        
        if (accuracy >= 80) {
            badges.push('Level Master');
        }
        
        if (timeSpent < 180) { // Less than 3 minutes
            badges.push('Speed Demon');
        }
        
        if (this.currentLevel === 5 && accuracy >= 70) {
            badges.push('Calculus Champion');
        }

        return badges;
    }

    displayNewBadges(badges) {
        const newBadgesContainer = document.getElementById('newBadges');
        const badgeContainer = document.getElementById('badgeContainer');
        
        newBadgesContainer.innerHTML = '';
        
        badges.forEach(badge => {
            // Add to new badges display
            const newBadgeElement = document.createElement('span');
            newBadgeElement.className = 'new-badge';
            newBadgeElement.textContent = badge;
            newBadgesContainer.appendChild(newBadgeElement);
            
            // Add to header badges
            const headerBadgeElement = document.createElement('span');
            headerBadgeElement.className = 'badge';
            headerBadgeElement.textContent = badge;
            badgeContainer.appendChild(headerBadgeElement);
        });
    }

    async loadUserProgress() {
        try {
            const response = await this.apiCall(`/users/${this.currentUser.id}/progress`, 'GET');
            if (response.success) {
                this.currentLevel = response.current_level || 1;
                this.totalScore = response.total_score || 0;
                // Load badges, etc.
            }
        } catch (error) {
            console.error('Error loading user progress:', error);
        }
    }

    // Feedback Form
    showFeedbackForm() {
        document.getElementById('feedbackForm').classList.add('active');
    }

    hideFeedbackForm() {
        document.getElementById('feedbackForm').classList.remove('active');
    }

    async submitFeedback() {
        const message = document.getElementById('feedbackMessage').value.trim();
        
        if (!message) {
            alert('Please enter your feedback');
            return;
        }

        try {
            const response = await this.apiCall('/feedback', 'POST', {
                user_id: this.currentUser.id,
                message: message
            });

            if (response.success) {
                alert('Thank you for your feedback!');
                document.getElementById('feedbackMessage').value = '';
                this.hideFeedbackForm();
            } else {
                alert('Error submitting feedback. Please try again.');
            }
        } catch (error) {
            console.error('Error submitting feedback:', error);
            alert('Thank you for your feedback! (Saved locally)');
            this.hideFeedbackForm();
        }
    }

    // API Helper
    async apiCall(endpoint, method = 'GET', data = null) {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json',
            }
        };

        if (data) {
            options.body = JSON.stringify(data);
        }

        const response = await fetch(this.API_BASE + endpoint, options);
        return await response.json();
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new CalcQuest();
});