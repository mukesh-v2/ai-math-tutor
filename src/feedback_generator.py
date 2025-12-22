import random
from database import db
from ai_engine import ai_engine

class FeedbackGenerator:
    def __init__(self):
        self.encouragement_messages = {
            'Struggling': [
                "You're doing great! Keep practicing!",
                "Every mistake is a learning opportunity!",
                "Take your time - you're improving!",
                "Don't give up! You're making progress!",
                "Great effort! Let's try another one."
            ],
            'Average': [
                "Good job! You're on the right track.",
                "Nice work! Keep it up!",
                "You're improving steadily!",
                "Well done! Keep practicing.",
                "Great progress!"
            ],
            'Advanced': [
                "Excellent work! You're mastering this!",
                "Outstanding! You're doing amazing!",
                "Brilliant! Keep challenging yourself!",
                "Fantastic! You're a math star!",
                "Perfect! You're excelling!"
            ]
        }
    
    def generate_correct_feedback(self, student_id, question, time_spent, is_fast=False):
        """Generate feedback for correct answer"""
        learner_type = ai_engine.classify_learner(student_id)
        student = db.get_student(student_id)
        
        # Base message
        messages = []
        
        if learner_type == 'Struggling':
            messages.append("✅ Great job! You got it right!")
            messages.append("You're learning and improving with each question.")
            
        elif learner_type == 'Average':
            messages.append("✅ Correct! Well done.")
            if is_fast:
                messages.append(f"And you solved it quickly in {time_spent} seconds!")
            
        else:  # Advanced
            messages.append("✅ Excellent! Perfect answer.")
            if is_fast:
                messages.append(f"⚡ Lightning fast! Only {time_spent} seconds!")
        
        # Add encouragement
        messages.append(random.choice(self.encouragement_messages[learner_type]))
        
        # Check for milestones
        total_correct = student.get('total_correct', 0)
        if total_correct > 0 and total_correct % 10 == 0:
            messages.append(f"🏆 Milestone! You've answered {total_correct} questions correctly!")
        
        return {
            'type': 'success',
            'title': 'Correct!',
            'messages': messages,
            'icon': '✅',
            'show_next_button': True
        }
    
    def generate_incorrect_feedback(self, student_id, question, answer_given, 
                                   attempt_number=1):
        """Generate feedback for incorrect answer"""
        learner_type = ai_engine.classify_learner(student_id)
        
        messages = []
        
        if learner_type == 'Struggling':
            messages.append("Not quite right, but that's okay!")
            messages.append("Let's work through this together.")
            
            # Provide detailed hint
            if question.get('hint_text'):
                messages.append(f"💡 Hint: {question['hint_text']}")
            
            # Offer to show solution after 2 attempts
            if attempt_number >= 2:
                return {
                    'type': 'error',
                    'title': 'Let me help you',
                    'messages': messages,
                    'icon': '❌',
                    'show_solution': True,
                    'show_try_again': False,
                    'explanation': question.get('explanation', 'Review the steps carefully.')
                }
        
        elif learner_type == 'Average':
            messages.append("Not correct this time.")
            
            if attempt_number == 1:
                messages.append("Think about it and try again!")
                if question.get('hint_text'):
                    messages.append(f"💡 Hint: {question['hint_text']}")
        
        else:  # Advanced
            messages.append("Close, but not quite.")
            messages.append("Review your work and try again.")
        
        return {
            'type': 'error',
            'title': 'Try Again',
            'messages': messages,
            'icon': '❌',
            'show_try_again': True,
            'show_hint_button': learner_type != 'Advanced',
            'attempt_number': attempt_number
        }
    
    def generate_progress_feedback(self, student_id, session_stats):
        """Generate progress update feedback"""
        questions_attempted = session_stats.get('questions_attempted', 0)
        questions_correct = session_stats.get('questions_correct', 0)
        
        if questions_attempted == 0:
            return None
        
        accuracy = (questions_correct / questions_attempted) * 100
        
        messages = []
        messages.append(f"📊 Progress Update!")
        messages.append(f"Questions attempted: {questions_attempted}")
        messages.append(f"Correct answers: {questions_correct}")
        messages.append(f"Accuracy: {accuracy:.1f}%")
        
        # Performance assessment
        if accuracy >= 80:
            messages.append("🌟 Excellent work! You're doing great!")
        elif accuracy >= 60:
            messages.append("👍 Good job! Keep practicing!")
        else:
            messages.append("💪 Keep trying! You're learning!")
        
        return {
            'type': 'info',
            'title': 'Your Progress',
            'messages': messages,
            'icon': '📊'
        }
    
    def generate_mastery_feedback(self, student_id, topic):
        """Generate feedback when topic is mastered"""
        mastery = db.get_topic_mastery(student_id, topic)
        
        if mastery >= 90:
            return {
                'type': 'achievement',
                'title': '🏆 Topic Mastered!',
                'messages': [
                    f"Congratulations! You've mastered {topic}!",
                    f"Your mastery score: {mastery:.1f}%",
                    "You're ready for more advanced topics!",
                    "🎉 Achievement Unlocked: Topic Master!"
                ],
                'icon': '🏆',
                'show_next_topic': True
            }
        elif mastery >= 75:
            return {
                'type': 'success',
                'title': 'Almost There!',
                'messages': [
                    f"Great progress on {topic}!",
                    f"Your mastery score: {mastery:.1f}%",
                    "Just a bit more practice to master this topic!"
                ],
                'icon': '⭐'
            }
        
        return None
    
    def generate_session_summary(self, student_id, session_id):
        """Generate end-of-session summary"""
        session = db.sessions.find_one({'session_id': session_id})
        
        if not session:
            return None
        
        questions_attempted = session.get('questions_attempted', 0)
        questions_correct = session.get('questions_correct', 0)
        accuracy = (questions_correct / questions_attempted * 100) if questions_attempted > 0 else 0
        
        messages = []
        messages.append("📝 Session Summary")
        messages.append(f"Questions completed: {questions_attempted}")
        messages.append(f"Correct answers: {questions_correct}")
        messages.append(f"Session accuracy: {accuracy:.1f}%")
        
        # Get learner insights
        insights = ai_engine.get_learner_insights(student_id)
        
        if insights['strengths']:
            messages.append(f"\n💪 Your strengths: {', '.join(insights['strengths'])}")
        
        if insights['areas_to_improve']:
            messages.append(f"\n📚 Practice more: {', '.join(insights['areas_to_improve'])}")
        
        return {
            'type': 'summary',
            'title': 'Session Complete!',
            'messages': messages,
            'insights': insights,
            'icon': '📝'
        }
    
    def generate_hint(self, question, student_id, time_elapsed):
        """Generate contextual hint"""
        learner_type = ai_engine.classify_learner(student_id)
        
        # Base hint from question
        hint = question.get('hint_text', 'Think about the problem step by step.')
        
        # Add extra support for struggling learners
        if learner_type == 'Struggling':
            hint = f"💡 Let me help: {hint}\n\nTake your time and work through it carefully."
        
        return hint

# Singleton instance
feedback_generator = FeedbackGenerator()
