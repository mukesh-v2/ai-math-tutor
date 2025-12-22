import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import StandardScaler
import pickle
import os
from database import db
import config

class AIEngine:
    def __init__(self):
        self.learner_classifier = None
        self.performance_predictor = None
        self.scaler = StandardScaler()
        
        # Try to load existing models
        self._load_models()
    
    def _load_models(self):
        """Load pre-trained models if they exist"""
        if os.path.exists(config.CLUSTERING_MODEL_PATH):
            with open(config.CLUSTERING_MODEL_PATH, 'rb') as f:
                self.learner_classifier = pickle.load(f)
            print("Loaded learner classifier model")
        
        if os.path.exists(config.PREDICTION_MODEL_PATH):
            with open(config.PREDICTION_MODEL_PATH, 'rb') as f:
                self.performance_predictor = pickle.load(f)
            print("Loaded performance predictor model")
    
    def _save_models(self):
        """Save trained models"""
        os.makedirs('models', exist_ok=True)
        
        if self.learner_classifier:
            with open(config.CLUSTERING_MODEL_PATH, 'wb') as f:
                pickle.dump(self.learner_classifier, f)
        
        if self.performance_predictor:
            with open(config.PREDICTION_MODEL_PATH, 'wb') as f:
                pickle.dump(self.performance_predictor, f)
    
    def train_learner_classifier(self, training_data=None):
        """Train K-Means clustering model to classify learners"""
        if training_data is None:
            # Get all students' performance data
            students = db.get_all_students()
            if not students:
                print("No student data available for training")
                return
            
            training_data = []
            for student in students:
                metrics = db.get_performance_metrics(student['student_id'])
                training_data.append([
                    metrics['accuracy'],
                    metrics['avg_time'],
                    metrics['avg_hints']
                ])
            
            training_data = np.array(training_data)
        
        # Normalize features
        X_scaled = self.scaler.fit_transform(training_data)
        
        # Train K-Means with 3 clusters (Struggling, Average, Advanced)
        self.learner_classifier = KMeans(n_clusters=3, random_state=42)
        self.learner_classifier.fit(X_scaled)
        
        self._save_models()
        print("Learner classifier trained successfully")
    
    def classify_learner(self, student_id):
        """Classify a learner as Struggling/Average/Advanced"""
        # Get performance metrics
        metrics = db.get_performance_metrics(student_id)
        
        # Rule-based classification (more interpretable than clustering)
        accuracy = metrics['accuracy']
        avg_time = metrics['avg_time']
        avg_hints = metrics['avg_hints']
        
        # Struggling: Low accuracy, high time, many hints
        if accuracy < config.STRUGGLING_THRESHOLD:
            return 'Struggling'
        
        # Advanced: High accuracy, low time, few hints
        elif accuracy > config.ADVANCED_THRESHOLD and avg_time < 60 and avg_hints < 0.5:
            return 'Advanced'
        
        # Average: Everything else
        else:
            return 'Average'
    
    def predict_performance(self, student_id, topic):
        """Predict if student will answer next question correctly"""
        # Get recent performance on this topic
        topic_attempts = db.get_topic_attempts(student_id, topic)
        
        if not topic_attempts:
            return 0.5  # Default 50% probability
        
        # Calculate recent accuracy (last 5 questions)
        recent_attempts = topic_attempts[:5]
        recent_accuracy = sum(1 for a in recent_attempts if a['is_correct']) / len(recent_attempts)
        
        return recent_accuracy
    
    def recommend_difficulty(self, student_id, topic):
        """Recommend difficulty level for next question"""
        metrics = db.get_performance_metrics(student_id)
        learner_type = self.classify_learner(student_id)
        
        # Get current progress
        progress = db.get_progress(student_id, topic)
        current_difficulty = progress['current_difficulty'] if progress else 'Intermediate'
        
        accuracy = metrics['accuracy']
        
        # Decision logic
        if learner_type == 'Struggling' or accuracy < 0.4:
            return 'Beginner'
        elif learner_type == 'Advanced' or accuracy > 0.9:
            return 'Advanced'
        elif accuracy > 0.75:
            # Move up a level
            if current_difficulty == 'Beginner':
                return 'Intermediate'
            elif current_difficulty == 'Intermediate':
                return 'Advanced'
            else:
                return 'Advanced'
        elif accuracy < 0.55:
            # Move down a level
            if current_difficulty == 'Advanced':
                return 'Intermediate'
            elif current_difficulty == 'Intermediate':
                return 'Beginner'
            else:
                return 'Beginner'
        else:
            return current_difficulty
    
    def recommend_format(self, student_id):
        """Recommend content format based on engagement patterns"""
        # Get recent attempts
        attempts = db.get_recent_attempts(student_id, limit=20)
        
        if not attempts:
            return 'Text'  # Default
        
        # Analyze which format leads to better performance
        format_performance = {}
        
        for attempt in attempts:
            fmt = attempt.get('content_format', 'Text')
            if fmt not in format_performance:
                format_performance[fmt] = {'correct': 0, 'total': 0}
            
            format_performance[fmt]['total'] += 1
            if attempt['is_correct']:
                format_performance[fmt]['correct'] += 1
        
        # Choose format with highest accuracy
        best_format = 'Text'
        best_accuracy = 0
        
        for fmt, stats in format_performance.items():
            accuracy = stats['correct'] / stats['total']
            if accuracy > best_accuracy:
                best_accuracy = accuracy
                best_format = fmt
        
        return best_format
    
    def get_learner_insights(self, student_id):
        """Get comprehensive insights about a learner"""
        metrics = db.get_performance_metrics(student_id)
        learner_type = self.classify_learner(student_id)
        student = db.get_student(student_id)
        
        insights = {
            'learner_type': learner_type,
            'overall_accuracy': metrics['accuracy'],
            'avg_time_per_question': metrics['avg_time'],
            'avg_hints_used': metrics['avg_hints'],
            'total_questions_attempted': metrics['total_attempts'],
            'strengths': [],
            'areas_to_improve': [],
            'recommendations': []
        }
        
        # Analyze performance by topic
        for topic in config.TOPICS.keys():
            mastery = db.get_topic_mastery(student_id, topic)
            if mastery > 75:
                insights['strengths'].append(config.TOPICS[topic])
            elif mastery < 50 and mastery > 0:
                insights['areas_to_improve'].append(config.TOPICS[topic])
        
        # Generate recommendations
        if learner_type == 'Struggling':
            insights['recommendations'].append("Practice with easier questions to build confidence")
            insights['recommendations'].append("Use visual aids and diagrams")
            insights['recommendations'].append("Take your time - accuracy is more important than speed")
        elif learner_type == 'Advanced':
            insights['recommendations'].append("Try challenge mode for harder problems")
            insights['recommendations'].append("Explore advanced topics")
            insights['recommendations'].append("Help peers by explaining concepts")
        else:
            insights['recommendations'].append("Keep practicing to improve accuracy")
            insights['recommendations'].append("Try to reduce time per question")
        
        return insights

# Singleton instance
ai_engine = AIEngine()
