# src/database.py
"""
Database Manager - MongoDB Atlas & Local Storage
UPDATED: Production-ready with MongoDB Atlas
"""
from datetime import datetime
import json
from pathlib import Path
from typing import Dict, List, Optional
import os

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Import config
import config

class Database:
    def __init__(self):
        """Initialize database connection"""
        self.use_mongodb = config.USE_MONGODB
        
        if self.use_mongodb:
            try:
                from pymongo import MongoClient
                from pymongo.errors import ConnectionFailure
                
                # Connect to MongoDB Atlas
                self.client = MongoClient(
                    config.MONGODB_URI,
                    serverSelectionTimeoutMS=5000,
                    connectTimeoutMS=10000,
                    socketTimeoutMS=10000
                )
                
                # Test connection
                self.client.admin.command('ping')
                
                # Get database and collections
                self.db = self.client[config.DB_NAME]
                self.students = self.db[config.STUDENTS_COLLECTION]
                self.attempts = self.db[config.ATTEMPTS_COLLECTION]
                self.knowledge_states = self.db[config.KNOWLEDGE_STATES_COLLECTION]
                
                # Create indexes for better performance
                self.students.create_index('student_id', unique=True)
                self.students.create_index('email', unique=True)
                self.attempts.create_index('student_id')
                self.attempts.create_index([('student_id', 1), ('timestamp', -1)])
                self.knowledge_states.create_index([('student_id', 1), ('skill', 1)])
                
                print("✅ Connected to MongoDB Atlas")
                
            except Exception as e:
                print(f"❌ MongoDB connection failed: {e}")
                print("Falling back to local storage...")
                self.use_mongodb = False
                self._init_local_storage()
        else:
            self._init_local_storage()
    
    def _init_local_storage(self):
        """Initialize local JSON storage"""
        self.students_file = config.STUDENTS_FILE
        self.attempts_file = config.ATTEMPTS_FILE
        self.knowledge_states_file = config.KNOWLEDGE_STATES_FILE
        
        # Load existing data
        self.students_data = self._load_json(self.students_file, [])
        self.attempts_data = self._load_json(self.attempts_file, [])
        self.knowledge_states_data = self._load_json(self.knowledge_states_file, [])
        
        print("✅ Using local storage")
    
    def _load_json(self, filepath, default):
        """Load JSON file"""
        if filepath.exists():
            try:
                with open(filepath, 'r') as f:
                    return json.load(f)
            except:
                return default
        return default
    
    def save_local_data(self):
        """Save local data to JSON files"""
        if not self.use_mongodb:
            with open(self.students_file, 'w') as f:
                json.dump(self.students_data, f, indent=2, default=str)
            with open(self.attempts_file, 'w') as f:
                json.dump(self.attempts_data, f, indent=2, default=str)
            with open(self.knowledge_states_file, 'w') as f:
                json.dump(self.knowledge_states_data, f, indent=2, default=str)
    
    # ==================== STUDENT OPERATIONS ====================
    
    def create_student(self, student_id, name, email, grade):
        """Create new student"""
        student = {
            'student_id': student_id,
            'name': name,
            'email': email,
            'grade': grade,
            'learner_type': 'Average',
            'total_questions': 0,
            'total_correct': 0,
            'overall_accuracy': 0.0,
            'total_xp': 0,
            'badges': [],
            'streak_days': 0,
            'created_at': datetime.now().isoformat()
        }
        
        if self.use_mongodb:
            try:
                self.students.insert_one(student)
            except Exception as e:
                print(f"Error creating student: {e}")
        else:
            self.students_data.append(student)
            self.save_local_data()
        
        return student
    
    def get_student(self, student_id):
        """Get student by ID"""
        if self.use_mongodb:
            return self.students.find_one({'student_id': student_id})
        else:
            for student in self.students_data:
                if student.get('student_id') == student_id:
                    return student
        return None
    
    def update_student(self, student_id, updates):
        """Update student data"""
        if self.use_mongodb:
            self.students.update_one(
                {'student_id': student_id},
                {'$set': updates}
            )
        else:
            for student in self.students_data:
                if student.get('student_id') == student_id:
                    student.update(updates)
                    break
            self.save_local_data()
    
    # ==================== ATTEMPT OPERATIONS ====================
    
    def log_attempt(self, attempt_data):
        """Log student attempt"""
        attempt_data['timestamp'] = datetime.now().isoformat()
        
        if self.use_mongodb:
            self.attempts.insert_one(attempt_data)
        else:
            self.attempts_data.append(attempt_data)
            self.save_local_data()
        
        # Update student stats
        self._update_student_stats(attempt_data)
    
    def _update_student_stats(self, attempt_data):
        """Update student statistics after attempt"""
        student = self.get_student(attempt_data['student_id'])
        
        if student:
            total_q = student.get('total_questions', 0) + 1
            total_c = student.get('total_correct', 0) + (1 if attempt_data['is_correct'] else 0)
            accuracy = total_c / total_q if total_q > 0 else 0
            
            self.update_student(attempt_data['student_id'], {
                'total_questions': total_q,
                'total_correct': total_c,
                'overall_accuracy': accuracy
            })
    
    def get_recent_attempts(self, student_id, limit=50):
        """Get recent attempts for student"""
        if self.use_mongodb:
            attempts = list(self.attempts.find(
                {'student_id': student_id}
            ).sort('timestamp', -1).limit(limit))
            return attempts
        else:
            student_attempts = [
                a for a in self.attempts_data 
                if a.get('student_id') == student_id
            ]
            student_attempts.sort(
                key=lambda x: x.get('timestamp', ''),
                reverse=True
            )
            return student_attempts[:limit]
    
    def get_topic_attempts(self, student_id, topic):
        """Get attempts for specific topic"""
        if self.use_mongodb:
            return list(self.attempts.find({
                'student_id': student_id,
                'topic': topic
            }))
        else:
            return [
                a for a in self.attempts_data
                if a.get('student_id') == student_id and a.get('topic') == topic
            ]
    
    # ==================== KNOWLEDGE STATE OPERATIONS ====================
    
    def update_knowledge_state(self, student_id, skill, probability):
        """Update BKT knowledge state"""
        state = {
            'student_id': student_id,
            'skill': skill,
            'probability': probability,
            'last_updated': datetime.now().isoformat()
        }
        
        if self.use_mongodb:
            self.knowledge_states.update_one(
                {'student_id': student_id, 'skill': skill},
                {'$set': state},
                upsert=True
            )
        else:
            # Find and update or append
            found = False
            for ks in self.knowledge_states_data:
                if (ks.get('student_id') == student_id and 
                    ks.get('skill') == skill):
                    ks.update(state)
                    found = True
                    break
            
            if not found:
                self.knowledge_states_data.append(state)
            
            self.save_local_data()
    
    def get_knowledge_state(self, student_id, skill):
        """Get knowledge state for skill"""
        if self.use_mongodb:
            state = self.knowledge_states.find_one({
                'student_id': student_id,
                'skill': skill
            })
            return state.get('probability', config.BKT_PARAMS['p_init']) if state else config.BKT_PARAMS['p_init']
        else:
            for ks in self.knowledge_states_data:
                if (ks.get('student_id') == student_id and 
                    ks.get('skill') == skill):
                    return ks.get('probability', config.BKT_PARAMS['p_init'])
            return config.BKT_PARAMS['p_init']
    
    def get_all_knowledge_states(self, student_id):
        """Get all knowledge states for student"""
        if self.use_mongodb:
            return list(self.knowledge_states.find({'student_id': student_id}))
        else:
            return [
                ks for ks in self.knowledge_states_data
                if ks.get('student_id') == student_id
            ]
    
    # ==================== ANALYTICS ====================
    
    def get_performance_metrics(self, student_id):
        """Get comprehensive performance metrics"""
        attempts = self.get_recent_attempts(student_id, limit=1000)
        
        if not attempts:
            return {
                'total_attempts': 0,
                'accuracy': 0,
                'avg_time': 0,
                'avg_hints': 0
            }
        
        correct = sum(1 for a in attempts if a.get('is_correct'))
        total_time = sum(a.get('time_spent_seconds', 0) for a in attempts)
        total_hints = sum(a.get('hints_used', 0) for a in attempts)
        
        return {
            'total_attempts': len(attempts),
            'accuracy': correct / len(attempts) if attempts else 0,
            'avg_time': total_time / len(attempts) if attempts else 0,
            'avg_hints': total_hints / len(attempts) if attempts else 0
        }
    
    def get_topic_mastery(self, student_id, topic):
        """Calculate topic mastery percentage"""
        attempts = self.get_topic_attempts(student_id, topic)
        
        if not attempts:
            return 0.0
        
        # Weight recent attempts more heavily
        recent = attempts[-20:] if len(attempts) > 20 else attempts
        correct = sum(1 for a in recent if a.get('is_correct'))
        
        mastery = (correct / len(recent)) * 100
        return round(mastery, 1)
    
    def get_all_students(self):
        if self.use_mongodb:
            return list(self.students.find())
        else:
            return self.students_data
    
    def get_student_by_email(self, email):
        if self.use_mongodb:
            return self.students.find_one({'email': email})
        else:
            for student in self.students_data:
                if student.get('email') == email:
                    return student
        return None

    def is_teacher(self, email):
        """Check if email belongs to a teacher"""
        if not email:
            return False
        
        # Import config here to avoid circular imports
        import config
        
        # Get teacher emails from config
        teacher_emails = getattr(config, 'TEACHER_EMAILS', [])
        
        # If it's a string, convert to list
        if isinstance(teacher_emails, str):
            teacher_emails = [e.strip() for e in teacher_emails.split(',')]
        
        # Check if email is in teacher list (case-insensitive)
        return email.lower() in [t.lower().strip() for t in teacher_emails]
    
    def get_all_students(self):
        """Get all students (for teachers)"""
        if self.use_mongodb:
            return list(self.students.find())
        else:
            return self.students_data
    
    def get_student_by_email(self, email):
        """Get student by email"""
        if self.use_mongodb:
            return self.students.find_one({'email': email})
        else:
            for student in self.students_data:
                if student.get('email', '').lower() == email.lower():
                    return student
        return None
    
    def get_class_stats(self):
        """Get overall class statistics"""
        students = self.get_all_students()
        
        if not students:
            return {
                'total_students': 0,
                'total_questions': 0,
                'avg_accuracy': 0,
                'avg_xp': 0
            }
        
        total_questions = sum(s.get('total_questions', 0) for s in students)
        total_correct = sum(s.get('total_correct', 0) for s in students)
        avg_accuracy = (total_correct / total_questions * 100) if total_questions > 0 else 0
        avg_xp = sum(s.get('total_xp', 0) for s in students) / len(students) if students else 0
        
        return {
            'total_students': len(students),
            'total_questions': total_questions,
            'avg_accuracy': round(avg_accuracy, 1),
            'avg_xp': round(avg_xp, 0)
        }
    
    def get_top_performers(self, limit=5):
        """Get top performing students by XP"""
        students = self.get_all_students()
        
        if not students:
            return []
        
        # Sort by XP (descending)
        sorted_students = sorted(
            students,
            key=lambda s: s.get('total_xp', 0),
            reverse=True
        )
        
        return sorted_students[:limit]
    
    def get_most_improved(self, limit=5):
        """Get most improved students based on recent accuracy"""
        students = self.get_all_students()
        improved = []
        
        for student in students:
            student_id = student.get('student_id')
            if not student_id:
                continue
            
            attempts = self.get_recent_attempts(student_id, limit=50)
            
            if len(attempts) < 10:
                continue
            
            # Compare first 25% (oldest) vs last 25% (newest)
            quarter = len(attempts) // 4
            if quarter == 0:
                continue
            
            # Note: get_recent_attempts returns newest first, so we reverse the logic
            old_attempts = attempts[-quarter:]  # Oldest
            new_attempts = attempts[:quarter]    # Newest
            
            old_accuracy = sum(1 for a in old_attempts if a.get('is_correct')) / len(old_attempts) if old_attempts else 0
            new_accuracy = sum(1 for a in new_attempts if a.get('is_correct')) / len(new_attempts) if new_attempts else 0
            
            improvement = new_accuracy - old_accuracy
            
            if improvement > 0:
                improved.append({
                    'student': student,
                    'improvement': improvement * 100
                })
        
        # Sort by improvement (descending)
        improved.sort(key=lambda x: x['improvement'], reverse=True)
        
        return [item['student'] for item in improved[:limit]]
    
    def get_learner_type_distribution(self):
        """Get distribution of learner types across all students"""
        students = self.get_all_students()
        
        distribution = {
            'Struggling': 0,
            'Average': 0,
            'Advanced': 0
        }
        
        for student in students:
            learner_type = student.get('learner_type', 'Average')
            if learner_type in distribution:
                distribution[learner_type] += 1
            else:
                distribution['Average'] += 1
        
        return distribution
    
    def get_topic_performance_all_students(self, topic):
        """Get performance metrics for a topic across all students"""
        students = self.get_all_students()
        
        total_attempts = 0
        total_correct = 0
        total_time = 0
        
        for student in students:
            student_id = student.get('student_id')
            if not student_id:
                continue
            
            attempts = self.get_topic_attempts(student_id, topic)
            
            total_attempts += len(attempts)
            total_correct += sum(1 for a in attempts if a.get('is_correct'))
            total_time += sum(a.get('time_spent_seconds', 0) for a in attempts)
        
        accuracy = (total_correct / total_attempts * 100) if total_attempts > 0 else 0
        avg_time = total_time / total_attempts if total_attempts > 0 else 0
        
        return {
            'total_attempts': total_attempts,
            'total_correct': total_correct,
            'accuracy': round(accuracy, 1),
            'avg_time': round(avg_time, 1)
        }

# Global database instance
db = Database()
