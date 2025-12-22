from database import db
from ai_engine import ai_engine
import config

class ContentSelector:
    def __init__(self):
        pass
    
    def select_next_question(self, student_id, topic, session_id):
        """Select the most appropriate next question for the student"""
        # Get recommended difficulty
        difficulty = ai_engine.recommend_difficulty(student_id, topic)
        
        # Get a question at this difficulty level
        question = db.get_random_question(topic, difficulty)
        
        if not question:
            # Fallback to any question in the topic
            question = db.get_random_question(topic, None)
        
        if question:
            # Get recommended format
            recommended_format = ai_engine.recommend_format(student_id)
            question['recommended_format'] = recommended_format
            
            # Determine hint availability
            learner_type = ai_engine.classify_learner(student_id)
            question['hints_enabled'] = learner_type == 'Struggling'
            question['auto_hint'] = learner_type == 'Struggling'
        
        return question
    
    def should_provide_hint(self, student_id, time_elapsed):
        """Decide if a hint should be shown automatically"""
        learner_type = ai_engine.classify_learner(student_id)
        
        # Auto-show hint for struggling learners after 30 seconds
        if learner_type == 'Struggling' and time_elapsed > 30:
            return True
        
        # Auto-show hint for average learners after 60 seconds
        if learner_type == 'Average' and time_elapsed > 60:
            return True
        
        return False
    
    def adapt_content_format(self, question, student_id):
        """Adapt question format based on learner preferences"""
        format_type = ai_engine.recommend_format(student_id)
        
        # Add format-specific enhancements
        if format_type == 'Visual':
            question['show_diagram'] = True
            question['use_colors'] = True
        elif format_type == 'Video':
            question['show_video_tutorial'] = True
        elif format_type == 'Practice':
            question['show_similar_examples'] = True
        
        return question
    
    def get_content_recommendations(self, student_id, topic):
        """Get personalized content recommendations"""
        learner_type = ai_engine.classify_learner(student_id)
        mastery = db.get_topic_mastery(student_id, topic)
        
        recommendations = {
            'next_difficulty': ai_engine.recommend_difficulty(student_id, topic),
            'recommended_format': ai_engine.recommend_format(student_id),
            'practice_mode': 'Guided' if learner_type == 'Struggling' else 'Independent',
            'enable_hints': learner_type != 'Advanced',
            'enable_timer': learner_type == 'Advanced',
            'review_needed': mastery < 60,
            'ready_for_advanced': mastery > 85
        }
        
        return recommendations
    
    def adjust_difficulty_dynamically(self, student_id, topic, current_difficulty):
        """Adjust difficulty based on recent performance"""
        # Get last 5 attempts for this topic
        recent_attempts = db.get_topic_attempts(student_id, topic)[:5]
        
        if not recent_attempts:
            return current_difficulty
        
        # Calculate recent accuracy
        recent_correct = sum(1 for a in recent_attempts if a['is_correct'])
        recent_accuracy = recent_correct / len(recent_attempts)
        
        # Decision logic for difficulty adjustment
        if recent_accuracy >= 0.80 and current_difficulty != 'Advanced':
            # Increase difficulty
            if current_difficulty == 'Beginner':
                return 'Intermediate'
            elif current_difficulty == 'Intermediate':
                return 'Advanced'
        
        elif recent_accuracy <= 0.40 and current_difficulty != 'Beginner':
            # Decrease difficulty
            if current_difficulty == 'Advanced':
                return 'Intermediate'
            elif current_difficulty == 'Intermediate':
                return 'Beginner'
        
        # Keep same difficulty
        return current_difficulty
    
    def get_next_topic_suggestion(self, student_id):
        """Suggest next topic based on mastery levels"""
        suggestions = []
        
        for topic_key, topic_name in config.TOPICS.items():
            mastery = db.get_topic_mastery(student_id, topic_key)
            
            if mastery < 50 and mastery > 0:
                # Low mastery - needs practice
                suggestions.append({
                    'topic': topic_name,
                    'topic_key': topic_key,
                    'reason': 'Needs more practice',
                    'priority': 'high',
                    'mastery': mastery
                })
            elif mastery >= 90:
                # High mastery - ready for next
                suggestions.append({
                    'topic': topic_name,
                    'topic_key': topic_key,
                    'reason': 'Mastered! Try advanced topics',
                    'priority': 'low',
                    'mastery': mastery
                })
            elif mastery == 0:
                # Not started
                suggestions.append({
                    'topic': topic_name,
                    'topic_key': topic_key,
                    'reason': 'New topic to explore',
                    'priority': 'medium',
                    'mastery': mastery
                })
        
        # Sort by priority (high first) and mastery (low first for practice)
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        suggestions.sort(key=lambda x: (priority_order[x['priority']], x['mastery']))
        
        return suggestions
    
    def should_take_break(self, student_id, session_id):
        """Determine if student should take a break"""
        session = db.sessions.find_one({'session_id': session_id})
        
        if not session:
            return False
        
        questions_attempted = session.get('questions_attempted', 0)
        
        # Suggest break after every 15 questions
        if questions_attempted > 0 and questions_attempted % 15 == 0:
            return True
        
        return False
    
    def get_practice_recommendations(self, student_id, topic):
        """Get specific practice recommendations"""
        learner_type = ai_engine.classify_learner(student_id)
        mastery = db.get_topic_mastery(student_id, topic)
        
        recommendations = {
            'recommended_questions': 10,
            'focus_areas': [],
            'practice_style': '',
            'estimated_time': 0
        }
        
        if learner_type == 'Struggling':
            recommendations['recommended_questions'] = 5
            recommendations['focus_areas'] = ['Basic concepts', 'Step-by-step practice']
            recommendations['practice_style'] = 'Guided with hints'
            recommendations['estimated_time'] = 30  # minutes
        
        elif learner_type == 'Average':
            recommendations['recommended_questions'] = 10
            recommendations['focus_areas'] = ['Mixed difficulty', 'Timed practice']
            recommendations['practice_style'] = 'Independent with optional hints'
            recommendations['estimated_time'] = 20
        
        else:  # Advanced
            recommendations['recommended_questions'] = 15
            recommendations['focus_areas'] = ['Advanced problems', 'Challenge mode']
            recommendations['practice_style'] = 'Self-paced challenges'
            recommendations['estimated_time'] = 15
        
        return recommendations
    
    def filter_questions_by_skill(self, student_id, topic, skill_id):
        """Filter questions by specific skill within a topic"""
        # Get all questions for topic
        questions = db.get_questions_by_topic(topic)
        
        # Filter by skill_id if provided
        if skill_id:
            questions = [q for q in questions if q.get('skill_id') == skill_id]
        
        # Get appropriate difficulty
        difficulty = ai_engine.recommend_difficulty(student_id, topic)
        
        # Filter by difficulty
        difficulty_filtered = [q for q in questions if q['difficulty'] == difficulty]
        
        if difficulty_filtered:
            return difficulty_filtered
        
        return questions  # Return all if no difficulty match
    
    def get_review_questions(self, student_id, topic):
        """Get questions for review (previously incorrect)"""
        # Get all attempts for this topic
        attempts = db.get_topic_attempts(student_id, topic)
        
        # Find questions that were answered incorrectly
        incorrect_question_ids = [a['question_id'] for a in attempts if not a['is_correct']]
        
        # Get unique incorrect questions
        unique_incorrect = list(set(incorrect_question_ids))
        
        # Fetch those questions from database
        review_questions = []
        for q_id in unique_incorrect[:5]:  # Limit to 5 review questions
            questions = db.questions.find({'question_id': q_id})
            for q in questions:
                review_questions.append(q)
        
        return review_questions
    
    def calculate_optimal_session_length(self, student_id):
        """Calculate optimal session length based on student performance"""
        metrics = db.get_performance_metrics(student_id)
        learner_type = ai_engine.classify_learner(student_id)
        
        # Base session length on learner type
        if learner_type == 'Struggling':
            optimal_questions = 8
            optimal_time = 25  # minutes
        elif learner_type == 'Average':
            optimal_questions = 12
            optimal_time = 20
        else:  # Advanced
            optimal_questions = 20
            optimal_time = 15
        
        return {
            'questions': optimal_questions,
            'estimated_minutes': optimal_time,
            'break_after': optimal_questions // 2
        }

# Singleton instance
content_selector = ContentSelector()
