# train_models.py
import sys
sys.path.insert(0, 'src')

from ai_engine import AIEngine
from database import db
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.tree import DecisionTreeClassifier
import pickle
import os

print("="*60)
print("TRAINING AI MODELS")
print("="*60)

# Create models directory
os.makedirs('models', exist_ok=True)

# Get all students
students = db.get_all_students()
print(f"\nFound {len(students)} students")

if len(students) < 10:
    print("❌ Not enough student data. Need at least 10 students.")
    print("Run data preprocessing first!")
    exit(1)

# Prepare training data
print("\nPreparing training data...")
training_data = []

for student in students:
    student_id = student['student_id']
    metrics = db.get_performance_metrics(student_id)
    
    # Feature vector: [accuracy, avg_time, avg_hints]
    training_data.append([
        metrics.get('accuracy', 0),
        metrics.get('avg_time', 60),
        metrics.get('avg_hints', 0)
    ])

training_data = np.array(training_data)
print(f"Training data shape: {training_data.shape}")

# Train K-Means Clustering Model
print("\n1. Training K-Means Clustering Model...")
kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
kmeans.fit(training_data)

# Save clustering model
with open('models/learner_classifier.pkl', 'wb') as f:
    pickle.dump(kmeans, f)
print("   ✓ Saved: models/learner_classifier.pkl")

# Train Decision Tree Predictor
print("\n2. Training Decision Tree Performance Predictor...")

# Create labels based on accuracy
labels = []
for data in training_data:
    accuracy = data[0]
    if accuracy < 0.50:
        labels.append(0)  # Struggling
    elif accuracy > 0.85:
        labels.append(2)  # Advanced
    else:
        labels.append(1)  # Average

labels = np.array(labels)

dt_classifier = DecisionTreeClassifier(max_depth=5, random_state=42)
dt_classifier.fit(training_data, labels)

# Save prediction model
with open('models/performance_predictor.pkl', 'wb') as f:
    pickle.dump(dt_classifier, f)
print("   ✓ Saved: models/performance_predictor.pkl")

# Print model statistics
print("\n" + "="*60)
print("MODEL TRAINING COMPLETE!")
print("="*60)
print(f"\nModels trained on {len(students)} students")
print(f"Feature dimensions: {training_data.shape[1]}")
print(f"K-Means clusters: 3 (Struggling, Average, Advanced)")
print(f"Decision Tree depth: 5")

print("\n📁 Models saved in: models/")
print("   - learner_classifier.pkl")
print("   - performance_predictor.pkl")

# Show cluster distribution
print("\n📊 Cluster Distribution:")
cluster_labels = kmeans.labels_
unique, counts = np.unique(cluster_labels, return_counts=True)
for cluster, count in zip(unique, counts):
    print(f"   Cluster {cluster}: {count} students ({count/len(students)*100:.1f}%)")

print("\n✅ Models ready to use!")
