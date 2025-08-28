# CalcQuest AI Feedback Service
# Integrates with Hugging Face API for intelligent feedback

import requests # type: ignore
import os
from typing import Optional
import json
import random

class AIFeedbackService:
    def __init__(self):
        """
        Initialize Hugging Face API service
        Set your Hugging Face API token in environment variables
        """
        self.api_token = os.environ.get('HUGGINGFACE_API_TOKEN', '')
        self.api_url = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium"
        
        # Fallback to a simpler model if DialoGPT is not available
        self.fallback_url = "https://api-inference.huggingface.co/models/facebook/blenderbot-400M-distill"
        
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
        
        # Template for generating educational feedback
        self.feedback_templates = {
            'correct': [
                "Excellent work! You correctly understood {concept}. {explanation}",
                "Perfect! Your understanding of {concept} is spot on. {explanation}",
                "Great job! You've mastered {concept}. {explanation}",
                "Outstanding! Your grasp of {concept} is excellent. {explanation}"
            ],
            'incorrect': [
                "Let's review {concept}. The correct answer is '{correct_answer}'. {explanation}",
                "Not quite right. For {concept}, remember that {correct_answer} is correct. {explanation}",
                "Good attempt! However, {concept} works differently. The answer is '{correct_answer}'. {explanation}",
                "Close, but let's clarify {concept}. The correct answer is '{correct_answer}'. {explanation}"
            ]
        }
        
        # Educational explanations for calculus concepts
        self.concept_explanations = {
            "Direct substitution in limits": "When finding limits, if the function is continuous at the point, you can directly substitute the value.",
            "Limits at infinity": "As x approaches infinity, terms with x in the denominator approach zero.",
            "Limit vs function value": "A limit can exist even if the function is not defined at that point.",
            "Important trigonometric limit": "This is a fundamental limit: lim(x→0) sin(x)/x = 1, used in many calculus proofs.",
            "Limits with indeterminate forms": "When you get 0/0, factor and cancel common terms to find the limit.",
            "Power rule": "For f(x) = x^n, the derivative is f'(x) = n·x^(n-1).",
            "Derivative of linear functions": "The derivative of a linear function is just its slope (coefficient of x).",
            "Derivative of constants": "Constants don't change, so their rate of change (derivative) is zero.",
            "Derivative of sine function": "The derivative of sin(x) is cos(x) - remember this fundamental rule!",
            "Derivative of exponential function": "e^x is special - it's its own derivative!",
            "Product rule": "For f(x)·g(x), the derivative is f'(x)·g(x) + f(x)·g'(x).",
            "Chain rule": "For composite functions, multiply the outer derivative by the inner derivative.",
            "Quotient rule": "For f(x)/g(x), use [f'(x)·g(x) - f(x)·g'(x)] / [g(x)]².",
            "Chain rule with logarithms": "For ln(u), the derivative is (1/u)·u' where u' is the derivative of the inside function.",
            "Logarithmic differentiation": "Use ln properties to simplify before differentiating complex expressions.",
            "Power rule for integration": "∫x^n dx = x^(n+1)/(n+1) + C, where n ≠ -1.",
            "Integration of sine function": "∫sin(x) dx = -cos(x) + C - note the negative sign!",
            "Integration of 1/x": "∫(1/x) dx = ln|x| + C - this is the special case when n = -1.",
            "Integration of exponential function": "∫e^x dx = e^x + C - e^x integrates to itself!",
            "Integration of polynomials": "Integrate each term separately using the power rule.",
            "Integration by substitution": "Let u equal the inside function, then du becomes part of the integral.",
            "Integration by parts": "Use ∫u dv = uv - ∫v du. Choose u and dv wisely!",
            "Integration of inverse trigonometric functions": "∫1/(x²+1) dx = arctan(x) + C is a standard form.",
            "Trigonometric integration": "Use trigonometric identities to simplify before integrating.",
            "Partial fraction decomposition": "Break complex fractions into simpler ones that are easier to integrate."
        }
    
    def get_feedback(self, question: str, correct_answer: str, user_answer: str, concept: str, is_correct: bool) -> str:
        """
        Generate intelligent feedback using Hugging Face API or fallback to template-based feedback
        """
        try:
            # First try to get AI-powered feedback
            if self.api_token:
                ai_feedback = self._get_ai_feedback(question, correct_answer, user_answer, concept, is_correct)
                if ai_feedback:
                    return ai_feedback
            
            # Fallback to template-based feedback
            return self._get_template_feedback(correct_answer, concept, is_correct)
            
        except Exception as e:
            print(f"AI Feedback error: {str(e)}")
            return self._get_template_feedback(correct_answer, concept, is_correct)
    
    def _get_ai_feedback(self, question: str, correct_answer: str, user_answer: str, concept: str, is_correct: bool) -> Optional[str]:
        """
        Get AI-powered feedback from Hugging Face API
        """
        try:
            # Construct prompt for the AI model
            if is_correct:
                prompt = f"Student correctly answered a calculus question about {concept}. The question was: '{question}' and they chose '{correct_answer}'. Provide encouraging educational feedback in 1-2 sentences."
            else:
                prompt = f"Student incorrectly answered a calculus question about {concept}. The question was: '{question}', they chose '{user_answer}' but the correct answer is '{correct_answer}'. Provide helpful educational feedback explaining why the correct answer is right in 1-2 sentences."
            
            # Try primary model first
            response = self._call_huggingface_api(self.api_url, prompt)
            
            if not response:
                # Try fallback model
                response = self._call_huggingface_api(self.fallback_url, prompt)
            
            if response:
                # Clean and format the response
                feedback = response.strip()
                
                # Ensure the feedback is educational and appropriate length
                if len(feedback) > 300:
                    feedback = feedback[:297] + "..."
                
                return feedback
            
        except Exception as e:
            print(f"Hugging Face API error: {str(e)}")
            return None
        
        return None
    
    def _call_huggingface_api(self, url: str, prompt: str) -> Optional[str]:
        """
        Make API call to Hugging Face
        """
        try:
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_length": 150,
                    "temperature": 0.7,
                    "do_sample": True,
                    "top_p": 0.9
                }
            }
            
            response = requests.post(url, headers=self.headers, json=payload, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                
                # Handle different response formats
                if isinstance(result, list) and len(result) > 0:
                    if 'generated_text' in result[0]:
                        return result[0]['generated_text'].replace(prompt, '').strip()
                    elif 'text' in result[0]:
                        return result[0]['text'].strip()
                elif isinstance(result, dict):
                    if 'generated_text' in result:
                        return result['generated_text'].replace(prompt, '').strip()
                    elif 'text' in result:
                        return result['text'].strip()
            
            return None
            
        except requests.exceptions.RequestException as e:
            print(f"API request error: {str(e)}")
            return None
        except Exception as e:
            print(f"API processing error: {str(e)}")
            return None
    
    def _get_template_feedback(self, correct_answer: str, concept: str, is_correct: bool) -> str:
        """
        Generate template-based feedback as fallback
        """
        try:
            # Get explanation for the concept
            explanation = self.concept_explanations.get(concept, "This is an important calculus concept to master.")
            
            # Choose appropriate template
            if is_correct:
                template = random.choice(self.feedback_templates['correct'])
                return template.format(concept=concept, explanation=explanation)
            else:
                template = random.choice(self.feedback_templates['incorrect'])
                return template.format(
                    concept=concept, 
                    correct_answer=correct_answer, 
                    explanation=explanation
                )
                
        except Exception as e:
            print(f"Template feedback error: {str(e)}")
            # Ultimate fallback
            if is_correct:
                return f"Great job! You correctly understood {concept}. Keep up the excellent work!"
            else:
                return f"Let's review {concept}. The correct answer is '{correct_answer}'. This concept is important for understanding calculus fundamentals."
    
    def get_concept_hint(self, concept: str) -> str:
        """
        Get a hint for a specific calculus concept
        """
        return self.concept_explanations.get(concept, "Remember to review the fundamental principles of this calculus concept.")
    
    def generate_encouragement(self, user_score: int, total_possible: int) -> str:
        """
        Generate encouraging message based on user performance
        """
        percentage = (user_score / total_possible) * 100 if total_possible > 0 else 0
        
        if percentage >= 90:
            return "Outstanding performance! You're mastering calculus concepts brilliantly!"
        elif percentage >= 80:
            return "Excellent work! You have a strong grasp of these calculus concepts!"
        elif percentage >= 70:
            return "Good job! You're making solid progress in understanding calculus!"
        elif percentage >= 60:
            return "Nice effort! Keep practicing these concepts and you'll improve!"
        else:
            return "Don't give up! Calculus takes practice. Review the concepts and try again!"
    
    def get_study_tip(self, level: int) -> str:
        """
        Get study tips based on the current level
        """
        tips = {
            1: "For limits, try graphing the function or making a table of values approaching the limit point.",
            2: "When learning derivatives, practice the basic rules first: power rule, constant rule, and sum rule.",
            3: "For advanced derivative rules, remember the acronyms: PEMDAS for order and 'LIATE' for integration by parts.",
            4: "Integration is the reverse of differentiation. If you know derivatives well, integration becomes easier!",
            5: "Advanced integration techniques require pattern recognition. Practice identifying which method to use."
        }
        
        return tips.get(level, "Keep practicing and reviewing the fundamental concepts!")