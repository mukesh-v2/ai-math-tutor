# src/ai_engine.py
"""
AI Engine - FIXED TO USE CONSISTENT MASTERY
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from database import db
import config

# Import AI models
from ai_models import (
    bkt_model,
    performance_predictor,
    student_clusterer,
    dkt_model
)

class AIEngine:
    def __init__(self):
        self.bkt = bkt_model
        self.predictor = performance_predictor
        self.clusterer = student_clusterer
        self.dkt = dkt_model
        
        # Load pre-trained models if available
        self._load_models()
    
    def _load_models(self):
        """Load saved AI models"""
        models_dir = config.MODELS_DIR
        
        # Load BKT
        bkt_path = models_dir / 'bkt_model.pkl'
        if bkt_path.exists():
            try:
                from ai_models import BayesianKnowledgeTracing
                self.bkt = BayesianKnowledgeTracing.load(bkt_path)
                print("✓ Loaded BKT model")
            except:
                pass
        
        # Load Performance Predictor
        pred_path = models_dir / 'performance_predictor.pkl'
        if pred_path.exists():
            try:
                from ai_models import PerformancePredictor
                self.predictor = PerformancePredictor.load(pred_path)
                print("✓ Loaded Performance Predictor")
            except:
                pass
        
        # Load Student Clusterer
        cluster_path = models_dir / 'student_clusterer.pkl'
        if cluster_path.exists():
            try:
                from ai_models import StudentClusterer
                self.clusterer = StudentClusterer.load(cluster_path)
                print("✓ Loaded Student Clusterer")
            except:
                pass
    
    def save_models(self):
        """Save all AI models"""
        models_dir = config.MODELS_DIR
        models_dir.mkdir(exist_ok=True)
        
        self.bkt.save(models_dir / 'bkt_model.pkl')
        self.predictor.save(models_dir / 'performance_predictor.pkl')
        self.clusterer.save(models_dir / 'student_clusterer.pkl')
        print("✓ Saved all AI models")
    
    # ==================== KNOWLEDGE TRACING ====================
    
    def update_knowledge_state(self, student_id, skill_id, is_correct):
        """Update student's knowledge state using BKT"""
        mastery_prob = self.bkt.update(student_id, skill_id, is_correct)
        return mastery_prob
    
    def get_skill_mastery(self, student_id, skill_id):
        """
        Get current mastery level for a skill
        FIXED: Returns same value as dashboard (0-100)
        """
        # Use database mastery calculation for consistency
        return db.get_topic_mastery(student_id, skill_id)
    
    def get_all_skill_mastery(self, student_id):
        """
        Get mastery for all skills
        FIXED: Uses database calculation, not BKT
        """
        skills = ['fractions', 'algebra', 'geometry']
        mastery = {}
        
        for skill in skills:
            mastery_percentage = db.get_topic_mastery(student_id, skill)
            mastery_probability = mastery_percentage / 100.0  # Convert to 0-1
            
            # Get BKT prediction for next performance
            bkt_pred = self.bkt.predict_next_performance(student_id, skill)
            
            mastery[skill] = {
                'probability': mastery_probability,  # Now matches dashboard!
                'percentage': mastery_percentage,
                'is_mastered': mastery_percentage >= 80,
                'predicted_next': bkt_pred
            }
        
        return mastery
    
    # ==================== PERFORMANCE PREDICTION ====================
    
    def predict_performance(self, student_id, question):
        """Predict probability of answering question correctly"""
        # Get student metrics
        student_data = self._get_student_features(student_id, question['topic'])
        
        # Get question features
        question_data = {
            'difficulty': question.get('difficulty', 'Intermediate'),
            'topic': question.get('topic', 'fractions')
        }
        
        # Extract features
        features = self.predictor.extract_features(student_data, question_data)
        
        # Predict
        if self.predictor.is_trained:
            ml_prediction = self.predictor.predict_proba(features)
        else:
            ml_prediction = 0.5
        
        # Combine with BKT prediction
        bkt_prediction = self.bkt.predict_next_performance(student_id, question['topic'])
        
        # Weighted average (60% ML, 40% BKT)
        final_prediction = 0.6 * ml_prediction + 0.4 * bkt_prediction
        
        return final_prediction
    
    def _get_student_features(self, student_id, topic):
        """Extract student features for prediction"""
        # Get recent attempts
        recent_attempts = db.get_recent_attempts(student_id, limit=10)
        topic_attempts = db.get_topic_attempts(student_id, topic)
        
        # Calculate metrics
        recent_accuracy = 0.5
        if recent_attempts:
            recent_accuracy = sum(1 for a in recent_attempts if a['is_correct']) / len(recent_attempts)
        
        topic_mastery = 0.5
        if topic_attempts:
            recent_topic = topic_attempts[:5]
            topic_mastery = sum(1 for a in recent_topic if a['is_correct']) / len(recent_topic)
        
        # Calculate consecutive patterns
        consecutive_correct = 0
        consecutive_incorrect = 0
        for attempt in recent_attempts:
            if attempt['is_correct']:
                consecutive_correct += 1
                consecutive_incorrect = 0
            else:
                consecutive_incorrect += 1
                consecutive_correct = 0
            if consecutive_correct > 0 or consecutive_incorrect > 0:
                break
        
        # Time since last attempt
        time_since_last = 0
        if recent_attempts:
            last_time = recent_attempts[0].get('timestamp', datetime.now())
            if isinstance(last_time, str):
                last_time = datetime.fromisoformat(last_time.replace('Z', '+00:00'))
            time_since_last = (datetime.now() - last_time).total_seconds() / 3600  # hours
        
        # Session accuracy
        session_accuracy = recent_accuracy
        
        return {
            'recent_accuracy': recent_accuracy,
            'topic_mastery': topic_mastery,
            'avg_time': np.mean([a.get('time_spent_seconds', 60) for a in recent_attempts]) if recent_attempts else 60,
            'avg_hints': np.mean([a.get('hints_used', 0) for a in recent_attempts]) if recent_attempts else 0,
            'total_attempts': len(recent_attempts),
            'time_since_last': time_since_last,
            'consecutive_correct': consecutive_correct,
            'consecutive_incorrect': consecutive_incorrect,
            'session_accuracy': session_accuracy
        }
    
    # ==================== LEARNER CLASSIFICATION ====================
    
    def classify_learner(self, student_id):
        """Classify learner using both rule-based and clustering"""
        metrics = db.get_performance_metrics(student_id)
        
        # Rule-based classification
        accuracy = metrics['accuracy']
        avg_time = metrics['avg_time']
        avg_hints = metrics['avg_hints']
        
        if accuracy < config.STRUGGLING_THRESHOLD:
            return 'Struggling'
        elif accuracy > config.ADVANCED_THRESHOLD and avg_time < 60:
            return 'Advanced'
        else:
            return 'Average'
    
    def get_learning_profile(self, student_id):
        """Get detailed learning profile using clustering"""
        student = db.get_student(student_id)
        
        if not student:
            return None
        
        metrics = {
            'overall_accuracy': student.get('overall_accuracy', 0.5),
            'avg_time': 60,
            'avg_hints': 0.5,
            'total_attempts': student.get('total_questions', 0)
        }
        
        # Get cluster assignment
        if self.clusterer.is_trained:
            cluster_id = self.clusterer.predict_cluster(metrics)
            cluster_profile = self.clusterer.get_cluster_profile(cluster_id)
        else:
            cluster_id = 0
            cluster_profile = {'profile_name': 'General Learner'}
        
        return {
            'cluster_id': cluster_id,
            'cluster_name': cluster_profile.get('profile_name', 'Unknown'),
            'learner_type': self.classify_learner(student_id),
            'metrics': metrics
        }
    
    # ==================== DIFFICULTY RECOMMENDATION ====================
    
    def recommend_difficulty(self, student_id, topic):
        """AI-powered difficulty recommendation"""
        # Use database mastery (matches dashboard now)
        mastery_percentage = db.get_topic_mastery(student_id, topic)
        
        # Get recent topic performance
        topic_attempts = db.get_topic_attempts(student_id, topic)
        recent_accuracy = 0.5
        
        if topic_attempts:
            recent = topic_attempts[:5]
            recent_accuracy = sum(1 for a in recent if a['is_correct']) / len(recent)
        
        # Combined score (use percentage / 100)
        mastery_prob = mastery_percentage / 100.0
        combined_score = 0.6 * mastery_prob + 0.4 * recent_accuracy
        
        # Adaptive thresholds
        if combined_score < 0.40:
            return 'Beginner'
        elif combined_score < 0.75:
            return 'Intermediate'
        else:
            return 'Advanced'
    
    def recommend_next_skill(self, student_id):
        """Recommend next skill to practice based on mastery gaps"""
        all_mastery = self.get_all_skill_mastery(student_id)
        
        # Find skill with lowest mastery (but not zero attempts)
        skills_by_mastery = sorted(
            all_mastery.items(),
            key=lambda x: x[1]['percentage']
        )
        
        for skill, data in skills_by_mastery:
            if data['percentage'] < 80:  # Not mastered
                return {
                    'skill': skill,
                    'current_mastery': data['percentage'],
                    'reason': f"Low mastery ({data['percentage']:.1f}%) - needs practice"
                }
        
        # All mastered, recommend highest
        return {
            'skill': skills_by_mastery[-1][0],
            'current_mastery': skills_by_mastery[-1][1]['percentage'],
            'reason': "All skills mastered! Keep practicing advanced topics"
        }
    
    # ==================== ADAPTIVE FEATURES ====================
    
    def should_show_hint(self, student_id, time_elapsed, question_difficulty):
        """Decide if hint should be shown based on AI analysis"""
        learner_type = self.classify_learner(student_id)
        
        # Time thresholds by difficulty
        thresholds = {
            'Beginner': 30,
            'Intermediate': 45,
            'Advanced': 60
        }
        
        threshold = thresholds.get(question_difficulty, 45)
        
        # Struggling learners get hints faster
        if learner_type == 'Struggling':
            threshold *= 0.7
        elif learner_type == 'Advanced':
            threshold *= 1.5
        
        return time_elapsed > threshold
    
    def calculate_optimal_difficulty_progression(self, student_id, topic):
        """Calculate optimal difficulty progression path"""
        mastery_percentage = db.get_topic_mastery(student_id, topic)
        predicted_success = self.bkt.predict_next_performance(student_id, topic)
        
        progression = []
        
        if mastery_percentage < 30:
            # Build foundation
            progression = ['Beginner', 'Beginner', 'Beginner', 'Intermediate']
        elif mastery_percentage < 60:
            # Mix of practice and challenge
            progression = ['Beginner', 'Intermediate', 'Intermediate', 'Intermediate']
        elif mastery_percentage < 85:
            # Push towards mastery
            progression = ['Intermediate', 'Intermediate', 'Advanced', 'Advanced']
        else:
            # Maintain and challenge
            progression = ['Intermediate', 'Advanced', 'Advanced', 'Advanced']
        
        return progression
    
    def get_adaptive_feedback_level(self, student_id, is_correct, attempt_number):
        """Determine level of feedback detail based on learner profile"""
        learner_type = self.classify_learner(student_id)
        
        if learner_type == 'Advanced':
            if is_correct:
                return 'minimal'
            else:
                return 'moderate' if attempt_number == 1 else 'detailed'
        
        elif learner_type == 'Struggling':
            return 'detailed'
        
        else:  # Average
            if is_correct:
                return 'moderate'
            else:
                return 'detailed' if attempt_number >= 2 else 'moderate'
    
    # ==================== INSIGHTS & ANALYTICS ====================
    
    def get_comprehensive_insights(self, student_id):
        """Generate comprehensive AI-powered insights"""
        # Basic metrics
        metrics = db.get_performance_metrics(student_id)
        student = db.get_student(student_id)
        
        # AI predictions
        skill_mastery = self.get_all_skill_mastery(student_id)
        learning_profile = self.get_learning_profile(student_id)
        next_skill = self.recommend_next_skill(student_id)
        
        # Feature importance (if model trained)
        feature_importance = {}
        if self.predictor.is_trained:
            feature_importance = self.predictor.get_feature_importance()
        
        insights = {
            'student_id': student_id,
            'learner_type': self.classify_learner(student_id),
            'learning_profile': learning_profile,
            'overall_metrics': metrics,
            'skill_mastery': skill_mastery,
            'next_recommended_skill': next_skill,
            'strengths': [],
            'areas_to_improve': [],
            'ai_recommendations': [],
            'feature_importance': feature_importance,
            'predicted_next_performance': {}
        }
        
        # Identify strengths and weaknesses
        for skill, data in skill_mastery.items():
            if data['percentage'] > 75:
                insights['strengths'].append({
                    'skill': skill,
                    'mastery': data['percentage'] / 100.0,
                    'status': 'Mastered' if data['is_mastered'] else 'Strong'
                })
            elif data['percentage'] < 50:
                insights['areas_to_improve'].append({
                    'skill': skill,
                    'mastery': data['percentage'] / 100.0,
                    'status': 'Needs Practice'
                })
        
        # Generate AI recommendations
        learner_type = insights['learner_type']
        
        if learner_type == 'Struggling':
            insights['ai_recommendations'].extend([
                "Focus on building strong foundations with Beginner level questions",
                "Use hints actively - they're designed to help you learn",
                f"Practice {next_skill['skill']} with guided support",
                "Take breaks between questions to avoid frustration"
            ])
        elif learner_type == 'Advanced':
            insights['ai_recommendations'].extend([
                "Challenge yourself with Advanced difficulty questions",
                f"Explore {next_skill['skill']} to expand your skills",
                "Try to solve questions without hints for deeper learning",
                "Consider peer tutoring to reinforce your knowledge"
            ])
        else:
            insights['ai_recommendations'].extend([
                "Balance practice between comfortable and challenging questions",
                f"Focus extra practice on {next_skill['skill']}",
                "Work on improving speed while maintaining accuracy",
                "Review mistakes to learn from them"
            ])
        
        return insights

# Global instance
ai_engine = AIEngine()
