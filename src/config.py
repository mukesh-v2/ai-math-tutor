# src/config.py
"""
Configuration Settings - COMPLETE WITH ALL THRESHOLDS
"""
import os
from pathlib import Path

USER_ROLES = ['student', 'teacher', 'admin']
TEACHER_FULL_ACCESS = True  # Can see all students

# ==================== PATHS ====================
# Base directories
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / 'data'
MODELS_DIR = BASE_DIR / 'models'
REPORTS_DIR = BASE_DIR / 'reports'

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

# ==================== DATABASE CONFIGURATION ====================
# MongoDB Atlas Configuration
USE_MONGODB = os.getenv('USE_MONGODB', 'False').lower() == 'true'
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb+srv://mukesh_achari:mukesh%400144@project.bfu4t1x.mongodb.net/?appName=Project')
DB_NAME = 'adaptive_math_tutor'

# Collections
STUDENTS_COLLECTION = 'students'
ATTEMPTS_COLLECTION = 'attempts'
KNOWLEDGE_STATES_COLLECTION = 'knowledge_states'

# Local Storage Paths (fallback)
STUDENTS_FILE = DATA_DIR / 'students.json'
ATTEMPTS_FILE = DATA_DIR / 'attempts.json'
KNOWLEDGE_STATES_FILE = DATA_DIR / 'knowledge_states.json'

# ==================== TOPICS ====================
TOPICS = {
    'fractions': 'Fractions',
    'algebra': 'Basic Algebra',
    'geometry': 'Geometry'
}

# ==================== DIFFICULTY LEVELS ====================
DIFFICULTY_LEVELS = ['Beginner', 'Intermediate', 'Advanced']

# ==================== LEARNER TYPES ====================
LEARNER_TYPES = ['Struggling', 'Average', 'Advanced']

# ==================== LEARNER CLASSIFICATION THRESHOLDS ====================
# Accuracy thresholds for learner classification
STRUGGLING_THRESHOLD = 0.60    # Below 60% = Struggling
ADVANCED_THRESHOLD = 0.85      # Above 85% = Advanced
# Between 60-85% = Average

# Time-based thresholds (seconds per question)
FAST_RESPONSE_TIME = 20        # Under 20s = Fast learner
SLOW_RESPONSE_TIME = 60        # Over 60s = Needs more time

# Hints usage thresholds
HIGH_HINTS_USAGE = 0.5         # Uses hints on 50%+ questions
LOW_HINTS_USAGE = 0.1          # Uses hints on 10%- questions

# Mastery thresholds
MASTERY_THRESHOLD = 0.75       # 75% knowledge probability = Mastered
STRUGGLING_MASTERY = 0.40      # Below 40% = Needs help

# ==================== BKT PARAMETERS ====================
BKT_PARAMS = {
    'p_init': 0.3,      # Initial knowledge probability
    'p_learn': 0.3,     # Learning rate
    'p_forget': 0.1,    # Forgetting rate
    'p_slip': 0.1,      # Slip probability (know but answer wrong)
    'p_guess': 0.2      # Guess probability (don't know but answer correct)
}

# ==================== HINT THRESHOLDS ====================
HINT_TIME_THRESHOLDS = {
    'Struggling': 15,    # Show hint after 15 seconds
    'Average': 30,       # Show hint after 30 seconds
    'Advanced': 45       # Show hint after 45 seconds
}

# ==================== APP SETTINGS ====================
QUESTIONS_PER_SESSION = 10
MIN_ATTEMPTS_FOR_CLASSIFICATION = 3
MIN_ATTEMPTS_FOR_INSIGHTS = 5
MIN_ATTEMPTS_FOR_BKT = 2           # Minimum attempts per skill for BKT

# ==================== MODEL FILES ====================
CLUSTERING_MODEL_FILE = MODELS_DIR / 'learner_clustering_model.pkl'
SCALER_FILE = MODELS_DIR / 'feature_scaler.pkl'
BKT_MODEL_FILE = MODELS_DIR / 'bkt_model.pkl'

# ==================== DATA FILES ====================
ASSISTMENTS_DATA_FILE = DATA_DIR / 'assistments_data.csv'
ASSISTMENTS_PREPROCESSED_FILE = DATA_DIR / 'assistments_preprocessed.csv'
GENERATED_QUESTIONS_FILE = DATA_DIR / 'generated_questions.csv'

# ==================== API KEYS ====================
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')

# ==================== FEATURE COLUMNS FOR ML ====================
FEATURE_COLUMNS = [
    'total_questions',
    'overall_accuracy',
    'avg_time_per_question',
    'avg_hints_per_question',
    'difficulty_beginner_pct',
    'difficulty_intermediate_pct',
    'difficulty_advanced_pct'
]

# ==================== CLUSTERING PARAMETERS ====================
N_CLUSTERS = 3  # Struggling, Average, Advanced
RANDOM_STATE = 42

# ==================== DIFFICULTY RECOMMENDATION ====================
# When to increase/decrease difficulty
DIFFICULTY_INCREASE_THRESHOLD = 0.80  # 80%+ accuracy → increase difficulty
DIFFICULTY_DECREASE_THRESHOLD = 0.50  # 50%- accuracy → decrease difficulty
DIFFICULTY_WINDOW_SIZE = 5            # Look at last 5 questions

# ==================== XP & GAMIFICATION ====================
XP_BASE = {
    'Beginner': 10,
    'Intermediate': 20,
    'Advanced': 35
}

XP_SPEED_BONUS_FAST = 10      # Bonus for answering in < 15s
XP_SPEED_BONUS_MEDIUM = 5     # Bonus for answering in < 30s
XP_NO_HINTS_BONUS = 5         # Bonus for not using hints
XP_CONSOLATION = 5            # XP for incorrect answers

# Level calculation
XP_PER_LEVEL = 100            # Base XP needed per level
LEVEL_EXPONENT = 2            # Level = sqrt(XP / 100) + 1

# ==================== BADGES ====================
BADGE_THRESHOLDS = {
    'first_steps': 1,              # Complete 1 question
    'quick_learner': 5,            # 5 quick answers
    'perfect_ten': 10,             # 10 correct streak
    'century_club': 100,           # 100 total questions
    'accuracy_ace': 20,            # 90%+ accuracy over 20 questions
    'week_warrior': 5,             # 5 day streak
    'no_hints_needed': 20,         # 20 questions without hints
    'advanced_explorer': 25        # 25 advanced questions
}

# ==================== LOGGING ====================
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = BASE_DIR / 'app.log'

# ==================== DEPLOYMENT ====================
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
PORT = int(os.getenv('PORT', 8501))
HOST = os.getenv('HOST', 'localhost')

# ==================== STREAMLIT CONFIG ====================
PAGE_TITLE = "Adaptive Math Tutor"
PAGE_ICON = "🧮"
LAYOUT = "wide"

# ==================== CONTENT SELECTION ====================
# Topic weights for content recommendation
TOPIC_WEAK_THRESHOLD = 0.60    # Below this = weak topic, prioritize
TOPIC_STRONG_THRESHOLD = 0.85  # Above this = strong topic, maintain

# ==================== FEEDBACK TYPES ====================
FEEDBACK_TYPES = {
    'correct_fast': 'Excellent! Quick thinking!',
    'correct_normal': 'Great job! Correct answer.',
    'correct_slow': 'Correct! Take your time to understand.',
    'incorrect_first': 'Not quite right. Try again!',
    'incorrect_second': 'Let\'s review the concept.',
    'hint_shown': 'Here\'s a hint to help you.'
}

# ==================== PERFORMANCE ANALYTICS ====================
# Time windows for analytics
RECENT_WINDOW_DAYS = 7         # Last 7 days
WEEKLY_WINDOW_DAYS = 7
MONTHLY_WINDOW_DAYS = 30

# Progress tracking
PROGRESS_CHECKPOINTS = [5, 10, 25, 50, 100, 250, 500, 1000]  # Question milestones

# ==================== SESSION SETTINGS ====================
SESSION_TIMEOUT_MINUTES = 30   # Auto-logout after 30 mins inactivity
MAX_QUESTIONS_PER_SESSION = 50 # Hard limit per session
DEFAULT_QUESTIONS_PER_SESSION = 10

# ==================== QUESTION BANK ====================
QUESTIONS_PER_TOPIC = 150      # Questions per topic in generated bank
TOTAL_QUESTIONS_GOAL = 300     # Total question bank size

# ==================== ERROR MESSAGES ====================
ERROR_NO_QUESTIONS = "No questions available for this topic. Please contact support."
ERROR_STUDENT_NOT_FOUND = "Student not found. Please log in again."
ERROR_DATABASE_CONNECTION = "Database connection error. Using local storage."
ERROR_INSUFFICIENT_DATA = "Not enough data for analysis. Complete more questions."

# ==================== SUCCESS MESSAGES ====================
SUCCESS_QUESTION_ANSWERED = "Answer recorded!"
SUCCESS_BADGE_EARNED = "🏆 New badge unlocked!"
SUCCESS_LEVEL_UP = "🎉 Level up!"
SUCCESS_SESSION_COMPLETE = "Session completed! Great work!"
