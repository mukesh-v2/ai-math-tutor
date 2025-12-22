# src/config.py
import os
from dotenv import load_dotenv

load_dotenv()

# MongoDB Atlas Configuration
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb+srv://mukesh_achari:mukesh%400144@project.bfu4t1x.mongodb.net/?appName=Project')
DATABASE_NAME = 'adaptive_math_tutor'

# Collections
STUDENTS_COLLECTION = 'students'
ATTEMPTS_COLLECTION = 'attempts'
PROGRESS_COLLECTION = 'progress'
QUESTIONS_COLLECTION = 'questions'
SESSIONS_COLLECTION = 'sessions'

# AI Model Configuration
# Use paths relative to project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(PROJECT_ROOT, 'models')
os.makedirs(MODELS_DIR, exist_ok=True)

CLUSTERING_MODEL_PATH = os.path.join(MODELS_DIR, 'learner_classifier.pkl')
PREDICTION_MODEL_PATH = os.path.join(MODELS_DIR, 'performance_predictor.pkl')

# Learning Thresholds
STRUGGLING_THRESHOLD = 0.50
ADVANCED_THRESHOLD = 0.85
TIME_THRESHOLD_MULTIPLIER = 1.5

# Difficulty Levels
DIFFICULTY_LEVELS = ['Beginner', 'Intermediate', 'Advanced']

# Content Formats
CONTENT_FORMATS = ['Visual', 'Text', 'Video', 'Practice']

# Topics
TOPICS = {
    'fractions': 'Fractions',
    'algebra': 'Basic Algebra',
    'geometry': 'Geometry Basics'
}
