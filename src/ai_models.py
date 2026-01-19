# src/ai_models.py
"""
Advanced AI Models for Adaptive Learning
- Deep Knowledge Tracing (DKT)
- Bayesian Knowledge Tracing (BKT)
- ML Performance Prediction
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import pickle
from datetime import datetime
import config

try:
    import torch
    import torch.nn as nn
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    print("⚠️  PyTorch not available. DKT model disabled.")

class BayesianKnowledgeTracing:
    """
    Bayesian Knowledge Tracing (BKT) Model
    Estimates probability that student has mastered a skill
    """
    def __init__(self):
        # BKT parameters (default values)
        self.L0 = 0.4  # P(L0) - probability of prior knowledge
        self.T = 0.3   # P(T) - probability of learning
        self.G = 0.2   # P(G) - probability of guess
        self.S = 0.1   # P(S) - probability of slip
        
        # Store knowledge states per student-skill
        self.knowledge_states = {}
    
    def initialize_skill(self, student_id, skill_id):
        """Initialize knowledge state for a skill"""
        key = f"{student_id}_{skill_id}"
        if key not in self.knowledge_states:
            self.knowledge_states[key] = self.L0
    
    def update(self, student_id, skill_id, is_correct):
        """
        Update knowledge state after observing performance
        
        Args:
            student_id: Student identifier
            skill_id: Skill identifier
            is_correct: Whether student answered correctly
        
        Returns:
            Updated probability of mastery
        """
        key = f"{student_id}_{skill_id}"
        self.initialize_skill(student_id, skill_id)
        
        # Current knowledge state
        L_t = self.knowledge_states[key]
        
        # Bayes rule update
        if is_correct:
            # P(L|correct) = P(correct|L)P(L) / P(correct)
            p_correct = L_t * (1 - self.S) + (1 - L_t) * self.G
            L_t1 = (L_t * (1 - self.S)) / p_correct
        else:
            # P(L|incorrect) = P(incorrect|L)P(L) / P(incorrect)
            p_incorrect = L_t * self.S + (1 - L_t) * (1 - self.G)
            L_t1 = (L_t * self.S) / p_incorrect
        
        # Update with learning probability
        L_t1 = L_t1 + (1 - L_t1) * self.T
        
        # Store updated state
        self.knowledge_states[key] = min(0.99, max(0.01, L_t1))
        
        return self.knowledge_states[key]
    
    def get_mastery_probability(self, student_id, skill_id):
        """Get current mastery probability"""
        key = f"{student_id}_{skill_id}"
        return self.knowledge_states.get(key, self.L0)
    
    def predict_next_performance(self, student_id, skill_id):
        """Predict probability of answering next question correctly"""
        L_t = self.get_mastery_probability(student_id, skill_id)
        return L_t * (1 - self.S) + (1 - L_t) * self.G
    
    def is_mastered(self, student_id, skill_id, threshold=0.95):
        """Check if skill is mastered"""
        return self.get_mastery_probability(student_id, skill_id) >= threshold
    
    def save(self, filepath):
        """Save BKT model"""
        with open(filepath, 'wb') as f:
            pickle.dump(self, f)
    
    @staticmethod
    def load(filepath):
        """Load BKT model"""
        with open(filepath, 'rb') as f:
            return pickle.load(f)


class DeepKnowledgeTracing(nn.Module):
    """
    Deep Knowledge Tracing (DKT) using LSTM
    Predicts future performance based on sequence of interactions
    """
    def __init__(self, input_dim=10, hidden_dim=128, num_layers=2):
        super(DeepKnowledgeTracing, self).__init__()
        
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch required for DKT")
        
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        
        # LSTM layer
        self.lstm = nn.LSTM(
            input_dim, 
            hidden_dim, 
            num_layers, 
            batch_first=True,
            dropout=0.2 if num_layers > 1 else 0
        )
        
        # Output layer
        self.fc = nn.Linear(hidden_dim, 1)
        self.sigmoid = nn.Sigmoid()
    
    def forward(self, x):
        """
        Forward pass
        
        Args:
            x: (batch_size, seq_len, input_dim)
        
        Returns:
            predictions: (batch_size, seq_len, 1)
        """
        # LSTM forward
        lstm_out, _ = self.lstm(x)
        
        # Predict for each timestep
        predictions = self.sigmoid(self.fc(lstm_out))
        
        return predictions
    
    def predict_next(self, interaction_sequence):
        """
        Predict performance on next question
        
        Args:
            interaction_sequence: Tensor of shape (1, seq_len, input_dim)
        
        Returns:
            probability of success
        """
        self.eval()
        with torch.no_grad():
            pred = self.forward(interaction_sequence)
            return pred[0, -1, 0].item()


class PerformancePredictor:
    """
    ML-based performance prediction using Random Forest
    """
    def __init__(self):
        self.model = GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=5,
            random_state=42
        )
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = [
            'recent_accuracy',
            'topic_mastery',
            'avg_time',
            'avg_hints',
            'total_attempts',
            'question_difficulty_num',
            'time_since_last',
            'consecutive_correct',
            'consecutive_incorrect',
            'session_accuracy'
        ]
    
    def extract_features(self, student_data, question_data):
        """
        Extract features for prediction
        
        Args:
            student_data: dict with student metrics
            question_data: dict with question properties
        
        Returns:
            feature vector
        """
        difficulty_map = {'Beginner': 0, 'Intermediate': 1, 'Advanced': 2}
        
        features = [
            student_data.get('recent_accuracy', 0.5),
            student_data.get('topic_mastery', 0.5),
            student_data.get('avg_time', 60),
            student_data.get('avg_hints', 0.5),
            student_data.get('total_attempts', 0),
            difficulty_map.get(question_data.get('difficulty', 'Intermediate'), 1),
            student_data.get('time_since_last', 0),
            student_data.get('consecutive_correct', 0),
            student_data.get('consecutive_incorrect', 0),
            student_data.get('session_accuracy', 0.5)
        ]
        
        return np.array(features).reshape(1, -1)
    
    def train(self, X, y):
        """
        Train the predictor
        
        Args:
            X: Feature matrix (n_samples, n_features)
            y: Labels (n_samples,)
        """
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        self.is_trained = True
        print(f"✓ Performance Predictor trained on {len(X)} samples")
    
    def predict_proba(self, features):
        """
        Predict probability of success
        
        Args:
            features: Feature vector
        
        Returns:
            Probability of answering correctly
        """
        if not self.is_trained:
            return 0.5  # Default
        
        features_scaled = self.scaler.transform(features)
        proba = self.model.predict_proba(features_scaled)[0]
        return proba[1] if len(proba) > 1 else 0.5
    
    def get_feature_importance(self):
        """Get feature importance scores"""
        if not self.is_trained:
            return {}
        
        importance = dict(zip(
            self.feature_names,
            self.model.feature_importances_
        ))
        return dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))
    
    def save(self, filepath):
        """Save model"""
        with open(filepath, 'wb') as f:
            pickle.dump(self, f)
    
    @staticmethod
    def load(filepath):
        """Load model"""
        try:
            with open(filepath, 'rb') as f:
                return pickle.load(f)
        except:
            return PerformancePredictor()


class StudentClusterer:
    """
    Cluster students into learning profiles
    """
    def __init__(self, n_clusters=5):
        self.n_clusters = n_clusters
        self.model = KMeans(n_clusters=n_clusters, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        self.cluster_profiles = {}
    
    def train(self, student_data):
        """
        Train clustering model
        
        Args:
            student_data: DataFrame with student metrics
        """
        features = student_data[[
            'overall_accuracy',
            'avg_time',
            'avg_hints',
            'total_attempts'
        ]].values
        
        features_scaled = self.scaler.fit_transform(features)
        self.model.fit(features_scaled)
        
        # Assign labels
        labels = self.model.labels_
        
        # Create cluster profiles
        for i in range(self.n_clusters):
            cluster_students = student_data[labels == i]
            self.cluster_profiles[i] = {
                'size': len(cluster_students),
                'avg_accuracy': cluster_students['overall_accuracy'].mean(),
                'avg_time': cluster_students['avg_time'].mean(),
                'avg_hints': cluster_students['avg_hints'].mean(),
                'profile_name': self._name_cluster(
                    cluster_students['overall_accuracy'].mean(),
                    cluster_students['avg_time'].mean()
                )
            }
        
        self.is_trained = True
        print(f"✓ Clustered students into {self.n_clusters} groups")
    
    def _name_cluster(self, accuracy, avg_time):
        """Assign meaningful names to clusters"""
        if accuracy > 0.85 and avg_time < 40:
            return "Fast Learners"
        elif accuracy > 0.85:
            return "Careful Achievers"
        elif accuracy < 0.50 and avg_time > 60:
            return "Struggling Learners"
        elif accuracy < 0.50:
            return "Quick Guessers"
        elif avg_time < 40:
            return "Speedy Students"
        else:
            return "Steady Learners"
    
    def predict_cluster(self, student_metrics):
        """Assign student to cluster"""
        if not self.is_trained:
            return 0
        
        features = np.array([[
            student_metrics['overall_accuracy'],
            student_metrics['avg_time'],
            student_metrics['avg_hints'],
            student_metrics['total_attempts']
        ]])
        
        features_scaled = self.scaler.transform(features)
        return self.model.predict(features_scaled)[0]
    
    def get_cluster_profile(self, cluster_id):
        """Get profile of a cluster"""
        return self.cluster_profiles.get(cluster_id, {})
    
    def save(self, filepath):
        """Save model"""
        with open(filepath, 'wb') as f:
            pickle.dump(self, f)
    
    @staticmethod
    def load(filepath):
        """Load model"""
        try:
            with open(filepath, 'rb') as f:
                return pickle.load(f)
        except:
            return StudentClusterer()


# Global instances
bkt_model = BayesianKnowledgeTracing()
performance_predictor = PerformancePredictor()
student_clusterer = StudentClusterer()

# Try to load DKT if PyTorch available
if TORCH_AVAILABLE:
    try:
        dkt_model = DeepKnowledgeTracing()
    except:
        dkt_model = None
else:
    dkt_model = None
