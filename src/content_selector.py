# src/content_selector.py
"""
Content Selector - Works with question bank
"""
from database import db
from ai_engine import ai_engine
from question_bank import question_bank
import config

class ContentSelector:
    def __init__(self):
        pass
    
    def select_next_question(self, student_id, topic):
        """Select appropriate question"""
        # Get recommended difficulty
        difficulty = ai_engine.recommend_difficulty(student_id, topic)
        
        # Get question from bank
        question = question_bank.get_question(topic, difficulty)
        
        if not question:
            return None
        
        # Add metadata
        learner_type = ai_engine.classify_learner(student_id)
        question['hints_enabled'] = (learner_type == 'Struggling')
        question['recommended_format'] = ai_engine.recommend_format(student_id)
        
        return question
    
    def should_provide_hint(self, student_id, time_elapsed):
        """Decide if hint should be shown"""
        learner_type = ai_engine.classify_learner(student_id)
        
        if learner_type == 'Struggling' and time_elapsed > 30:
            return True
        elif learner_type == 'Average' and time_elapsed > 60:
            return True
        
        return False

# Global instance
content_selector = ContentSelector()
