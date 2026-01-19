# src/question_bank.py
"""
Question Bank Manager
"""
import pandas as pd
from pathlib import Path
import random

class QuestionBank:
    def __init__(self):
        self.questions = []
        self.questions_by_topic = {}
        self.questions_by_difficulty = {}
        self.load_questions()
    
    def load_questions(self):
        """Load questions from CSV"""
        csv_path = Path('data/generated_questions.csv')
        
        if not csv_path.exists():
            print(f"Warning: Questions file not found at {csv_path}")
            return
        
        try:
            df = pd.read_csv(csv_path)
            
            # Convert to list of dicts
            for _, row in df.iterrows():
                # Parse options (stored as pipe-separated string)
                options = row['options'].split('|') if isinstance(row['options'], str) else []
                
                question = {
                    'question_id': row['question_id'],
                    'question_text': row['question_text'],
                    'options': options,
                    'correct': int(row['correct']),
                    'correct_answer': row['correct_answer'],
                    'explanation': row.get('explanation', ''),
                    'hint_text': row.get('hint_text', 'Try breaking the problem into steps'),
                    'difficulty': row['difficulty'],
                    'topic': row['topic'],
                    'skill_name': row.get('skill_name', row['topic'])
                }
                
                self.questions.append(question)
                
                # Index by topic
                if question['topic'] not in self.questions_by_topic:
                    self.questions_by_topic[question['topic']] = []
                self.questions_by_topic[question['topic']].append(question)
                
                # Index by difficulty
                if question['difficulty'] not in self.questions_by_difficulty:
                    self.questions_by_difficulty[question['difficulty']] = []
                self.questions_by_difficulty[question['difficulty']].append(question)
            
            print(f"✓ Loaded {len(self.questions)} questions")
            
        except Exception as e:
            print(f"Error loading questions: {e}")
    
    def get_question(self, topic=None, difficulty=None):
        """
        Get a random question
        
        Args:
            topic: Filter by topic (fractions, algebra, etc.)
            difficulty: Filter by difficulty (Beginner, Intermediate, Advanced)
        
        Returns:
            Question dict or None
        """
        candidates = self.questions.copy()
        
        # Filter by topic
        if topic and topic in self.questions_by_topic:
            candidates = [q for q in candidates if q['topic'] == topic]
        
        # Filter by difficulty
        if difficulty:
            candidates = [q for q in candidates if q['difficulty'] == difficulty]
        
        if not candidates:
            # Fallback: just return any question
            candidates = self.questions
        
        if not candidates:
            return None
        
        # Return random question with shuffled options
        question = random.choice(candidates).copy()
        
        # Shuffle options
        correct_answer = question['correct_answer']
        random.shuffle(question['options'])
        
        # Update correct index after shuffle
        question['correct'] = question['options'].index(correct_answer)
        
        return question
    
    def get_questions_by_skill(self, skill_name):
        """Get questions for a specific skill"""
        return [q for q in self.questions if q.get('skill_name', '') == skill_name]
    
    def get_question_count(self, topic=None, difficulty=None):
        """Get count of available questions"""
        candidates = self.questions
        
        if topic:
            candidates = [q for q in candidates if q['topic'] == topic]
        
        if difficulty:
            candidates = [q for q in candidates if q['difficulty'] == difficulty]
        
        return len(candidates)

# Global instance
question_bank = QuestionBank()
