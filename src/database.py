from pymongo import MongoClient
from datetime import datetime
import config
from pathlib import Path


class Database:
    def __init__(self):
        self.client = MongoClient(config.MONGODB_URI)
        self.db = self.client[config.DATABASE_NAME]
        
        # Collections
        self.students = self.db[config.STUDENTS_COLLECTION]
        self.attempts = self.db[config.ATTEMPTS_COLLECTION]
        self.progress = self.db[config.PROGRESS_COLLECTION]
        self.questions = self.db[config.QUESTIONS_COLLECTION]
        self.sessions = self.db[config.SESSIONS_COLLECTION]
        
        # Create indexes for better performance
        self._create_indexes()
    
    def _create_indexes(self):
        """Create database indexes"""
        self.students.create_index('student_id', unique=True)
        self.attempts.create_index([('student_id', 1), ('timestamp', -1)])
        self.progress.create_index([('student_id', 1), ('topic', 1)])
        self.questions.create_index('question_id', unique=True)
    
    # ==================== STUDENT METHODS ====================
    
    def create_student(self, student_id, name, grade=8):
        """Create a new student profile"""
        student = {
            'student_id': student_id,
            'name': name,
            'grade': grade,
            'learner_type': 'Average',
            'created_at': datetime.now(),
            'total_questions': 0,
            'total_correct': 0,
            'overall_accuracy': 0.0
        }
        self.students.insert_one(student)
        return student
    
    def get_student(self, student_id):
        """Get student profile"""
        return self.students.find_one({'student_id': student_id})
    
    def get_all_students(self):
        """Get all students"""
        return list(self.students.find({}, {'_id': 0}))
    
    def update_student_stats(self, student_id):
        """Update student's overall statistics"""
        # Get all attempts for this student
        attempts = list(self.attempts.find({'student_id': student_id}))
        
        if attempts:
            total_questions = len(attempts)
            total_correct = sum(1 for a in attempts if a['is_correct'])
            accuracy = total_correct / total_questions
            
            # Classify learner type
            if accuracy < config.STRUGGLING_THRESHOLD:
                learner_type = 'Struggling'
            elif accuracy > config.ADVANCED_THRESHOLD:
                learner_type = 'Advanced'
            else:
                learner_type = 'Average'
            
            self.students.update_one(
                {'student_id': student_id},
                {'$set': {
                    'total_questions': total_questions,
                    'total_correct': total_correct,
                    'overall_accuracy': accuracy,
                    'learner_type': learner_type,
                    'last_updated': datetime.now()
                }}
            )
    
    # ==================== ATTEMPT METHODS ====================
    
    def log_attempt(self, attempt_data):
        """Log a student's question attempt"""
        attempt = {
            'student_id': attempt_data['student_id'],
            'session_id': attempt_data['session_id'],
            'question_id': attempt_data['question_id'],
            'topic': attempt_data['topic'],
            'answer_given': attempt_data['answer_given'],
            'correct_answer': attempt_data['correct_answer'],
            'is_correct': attempt_data['is_correct'],
            'time_spent_seconds': attempt_data['time_spent_seconds'],
            'hints_used': attempt_data['hints_used'],
            'difficulty_level': attempt_data.get('difficulty_level', 'Intermediate'),
            'content_format': attempt_data.get('content_format', 'Text'),
            'attempt_number': attempt_data.get('attempt_number', 1),
            'timestamp': datetime.now()
        }
        result = self.attempts.insert_one(attempt)
        
        # Update student stats
        self.update_student_stats(attempt_data['student_id'])
        
        return result.inserted_id
    
    def get_recent_attempts(self, student_id, limit=10):
        """Get student's recent attempts"""
        return list(self.attempts.find(
            {'student_id': student_id}
        ).sort('timestamp', -1).limit(limit))
    
    def get_topic_attempts(self, student_id, topic):
        """Get all attempts for a specific topic"""
        return list(self.attempts.find({
            'student_id': student_id,
            'topic': topic
        }).sort('timestamp', -1))
    
    # ==================== PROGRESS METHODS ====================
    
    def update_progress(self, student_id, topic, mastery_score, 
                       current_difficulty, preferred_format):
        """Update student's progress for a topic"""
        progress = {
            'student_id': student_id,
            'topic': topic,
            'mastery_score': mastery_score,
            'current_difficulty': current_difficulty,
            'preferred_format': preferred_format,
            'last_updated': datetime.now()
        }
        
        self.progress.update_one(
            {'student_id': student_id, 'topic': topic},
            {'$set': progress},
            upsert=True
        )
    
    def get_progress(self, student_id, topic=None):
        """Get student's progress"""
        query = {'student_id': student_id}
        if topic:
            query['topic'] = topic
            return self.progress.find_one(query)
        return list(self.progress.find(query))
    
    # ==================== QUESTION METHODS ====================
    
    def add_question(self, question_data):
        """Add a question to the database"""
        question = {
            'question_id': question_data['question_id'],
            'topic': question_data['topic'],
            'question_text': question_data['question_text'],
            'correct_answer': question_data['correct_answer'],
            'difficulty': question_data['difficulty'],
            'format_type': question_data.get('format_type', 'Text'),
            'hint_text': question_data.get('hint_text', ''),
            'explanation': question_data.get('explanation', ''),
            'skill_id': question_data.get('skill_id', None)
        }
        self.questions.insert_one(question)
    
    def get_questions_by_topic(self, topic, difficulty=None):
        """Get questions for a topic"""
        query = {'topic': topic}
        if difficulty:
            query['difficulty'] = difficulty
        return list(self.questions.find(query, {'_id': 0}))
    
    def get_random_question(self, topic, difficulty):
        """Get a random question"""
        questions = self.get_questions_by_topic(topic, difficulty)
        if questions:
            import random
            return random.choice(questions)
        return None
    
    # ==================== SESSION METHODS ====================
    
    def create_session(self, student_id, topic):
        """Create a new learning session"""
        session = {
            'session_id': f"SESSION_{student_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            'student_id': student_id,
            'topic': topic,
            'start_time': datetime.now(),
            'end_time': None,
            'questions_attempted': 0,
            'questions_correct': 0,
            'status': 'active'
        }
        self.sessions.insert_one(session)
        return session['session_id']
    
    def end_session(self, session_id):
        """End a learning session"""
        self.sessions.update_one(
            {'session_id': session_id},
            {'$set': {
                'end_time': datetime.now(),
                'status': 'completed'
            }}
        )
    
    def update_session_stats(self, session_id, correct):
        """Update session statistics"""
        increment = {'questions_attempted': 1}
        if correct:
            increment['questions_correct'] = 1
        
        self.sessions.update_one(
            {'session_id': session_id},
            {'$inc': increment}
        )
    
    # ==================== ANALYTICS METHODS ====================
    
    def get_performance_metrics(self, student_id, last_n=10):
        """Calculate performance metrics for AI engine"""
        recent_attempts = self.get_recent_attempts(student_id, last_n)
        
        if not recent_attempts:
            return {
                'accuracy': 0.5,
                'avg_time': 60,
                'avg_hints': 0,
                'total_attempts': 0
            }
        
        correct_count = sum(1 for a in recent_attempts if a['is_correct'])
        total_time = sum(a['time_spent_seconds'] for a in recent_attempts)
        total_hints = sum(a['hints_used'] for a in recent_attempts)
        
        return {
            'accuracy': correct_count / len(recent_attempts),
            'avg_time': total_time / len(recent_attempts),
            'avg_hints': total_hints / len(recent_attempts),
            'total_attempts': len(recent_attempts)
        }
    
    def get_topic_mastery(self, student_id, topic):
        """Calculate mastery score for a topic"""
        attempts = self.get_topic_attempts(student_id, topic)
        
        if not attempts:
            return 0.0
        
        correct_count = sum(1 for a in attempts if a['is_correct'])
        return (correct_count / len(attempts)) * 100

# Singleton instance
db = Database()
