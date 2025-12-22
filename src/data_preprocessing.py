import pandas as pd
import numpy as np
from database import db
import config

class DataPreprocessor:
    def __init__(self, data_path):
        self.data_path = data_path
        self.df = None
    
    def load_and_clean_data(self):
        """Load and clean ASSISTments dataset"""
        print("Loading ASSISTments data...")
        
        # Try different encodings
        try:
            self.df = pd.read_csv(self.data_path, encoding='utf-8', low_memory=False)
        except UnicodeDecodeError:
            print("UTF-8 failed, trying latin-1 encoding...")
            try:
                self.df = pd.read_csv(self.data_path, encoding='latin-1', low_memory=False)
            except UnicodeDecodeError:
                print("Latin-1 failed, trying cp1252 encoding...")
                self.df = pd.read_csv(self.data_path, encoding='cp1252', low_memory=False)
        
        print(f"Original dataset: {len(self.df)} rows")
        
        # Drop rows with missing critical values
        self.df = self.df.dropna(subset=['user_id', 'problem_id', 'correct'])
        
        # Fill missing hint_count with 0
        self.df['hint_count'] = self.df['hint_count'].fillna(0)
        
        # Calculate time spent (if ms_first_response available)
        if 'ms_first_response' in self.df.columns:
            self.df['time_spent_seconds'] = self.df['ms_first_response'] / 1000
            # Remove outliers (< 5 seconds or > 600 seconds)
            self.df = self.df[
                (self.df['time_spent_seconds'] >= 5) & 
                (self.df['time_spent_seconds'] <= 600)
            ]
        else:
            # Assign default time if not available
            self.df['time_spent_seconds'] = 60
        
        print(f"Cleaned dataset: {len(self.df)} rows")
        
        return self.df
    
    def filter_math_topics(self):
        """Filter to relevant math topics"""
        # Define topic mapping for fractions and algebra
        fraction_keywords = ['fraction', 'divide', 'multiply fraction', 'add fraction', 
                           'subtract fraction', 'simplify fraction', 'equivalent fraction']
        algebra_keywords = ['algebra', 'equation', 'variable', 'solve for', 'linear',
                          'expression', 'simplify', 'coefficient']
        
        # Create topic column
        self.df['topic'] = 'other'
        
        if 'skill_name' in self.df.columns:
            skill_lower = self.df['skill_name'].str.lower()
            
            # Assign topics based on skill names
            for keyword in fraction_keywords:
                mask = skill_lower.str.contains(keyword, na=False, case=False)
                self.df.loc[mask, 'topic'] = 'fractions'
            
            for keyword in algebra_keywords:
                mask = skill_lower.str.contains(keyword, na=False, case=False)
                self.df.loc[mask, 'topic'] = 'algebra'
        
        # Keep only fractions and algebra (NO LIMITS)
        self.df = self.df[self.df['topic'].isin(['fractions', 'algebra'])]
        
        print(f"Filtered to math topics: {len(self.df)} rows")
        print(f"Topics distribution:\n{self.df['topic'].value_counts()}")
        
        return self.df
    
    def assign_difficulty_levels(self):
        """Assign difficulty levels based on problem correctness rates"""
        # Calculate average correctness per problem
        problem_difficulty = self.df.groupby('problem_id')['correct'].mean()
        
        # Map to difficulty levels
        def get_difficulty(correctness_rate):
            if correctness_rate > 0.75:
                return 'Beginner'
            elif correctness_rate > 0.50:
                return 'Intermediate'
            else:
                return 'Advanced'
        
        self.df['difficulty'] = self.df['problem_id'].map(problem_difficulty).apply(get_difficulty)
        
        print(f"Difficulty distribution:\n{self.df['difficulty'].value_counts()}")
        
        return self.df
    
    def create_student_profiles(self):
        """Create student profiles from data - NO LIMITS"""
        print("\nCreating student profiles...")
        
        students = self.df.groupby('user_id').agg({
            'correct': ['mean', 'sum', 'count'],
            'hint_count': 'mean',
            'time_spent_seconds': 'mean'
        }).reset_index()
        
        students.columns = ['student_id', 'accuracy', 'total_correct', 
                           'total_attempts', 'avg_hints', 'avg_time']
        
        # Add ALL students to database (NO LIMIT)
        print(f"Processing {len(students)} students...")
        
        count = 0
        for idx, row in students.iterrows():
            student_id = f"STU{str(int(row['student_id'])).zfill(6)}"
            
            # Check if student exists
            if not db.get_student(student_id):
                db.create_student(
                    student_id=student_id,
                    name=f"Student {int(row['student_id'])}",
                    grade=8
                )
                count += 1
                if count % 100 == 0:
                    print(f"  Created {count} students...")
        
        print(f"✓ Created {count} student profiles (Total: {len(students)})")
    
    def create_questions_from_problems(self):
        """Create question bank from ASSISTments problems - NO LIMITS"""
        print("\nCreating questions...")
        
        # Group by problem_id to get unique questions
        problems = self.df.groupby(['problem_id', 'topic', 'difficulty', 'skill_name']).first().reset_index()
        
        # Get ALL questions (NO LIMIT)
        fractions_q = problems[problems['topic'] == 'fractions']
        algebra_q = problems[problems['topic'] == 'algebra']
        
        all_questions = pd.concat([fractions_q, algebra_q])
        
        print(f"Processing {len(all_questions)} questions...")
        print(f"  Fractions: {len(fractions_q)}")
        print(f"  Algebra: {len(algebra_q)}")
        
        count = 0
        for idx, row in all_questions.iterrows():
            question_id = f"Q_{row['topic'].upper()}_{str(int(row['problem_id'])).zfill(6)}"
            
            # Generate question text based on topic
            if row['topic'] == 'fractions':
                question_text = self._generate_fraction_question()
            else:
                question_text = self._generate_algebra_question()
            
            question_data = {
                'question_id': question_id,
                'topic': row['topic'],
                'question_text': question_text,
                'correct_answer': self._generate_answer(row['topic']),
                'difficulty': row['difficulty'],
                'format_type': 'Text',
                'hint_text': self._generate_hint(row['topic'], row['difficulty']),
                'explanation': self._generate_explanation(row['topic']),
                'skill_id': row.get('skill_id', None),
                'skill_name': row.get('skill_name', 'Math')
            }
            
            try:
                db.add_question(question_data)
                count += 1
                if count % 100 == 0:
                    print(f"  Created {count} questions...")
            except Exception as e:
                # Skip duplicates
                pass
        
        print(f"✓ Created {count} questions")
    
    def _generate_fraction_question(self):
        """Generate a fraction question with calculated answer"""
        import random
        from fractions import Fraction
        num1, den1 = random.randint(1, 9), random.choice([2, 3, 4, 5, 6, 8])
        num2, den2 = random.randint(1, 9), random.choice([2, 3, 4, 5, 6, 8])
        operation = random.choice(['+', '-'])  # Only + and - for now
        frac1 = Fraction(num1, den1)
        frac2 = Fraction(num2, den2)
        if operation == '+':
            answer = frac1 + frac2
        else:
            answer = frac1 - frac2
        question_text = f"What is {num1}/{den1} {operation} {num2}/{den2}? (Simplify your answer)"
        answer_text = str(answer)  
        return question_text, answer_text
    
    def _generate_algebra_question(self):
        """Generate a sample algebra question"""
        import random
        a = random.randint(2, 10)
        b = random.randint(1, 20)
        c = random.randint(1, 50)
        question_type = random.choice(['solve', 'simplify'])
        
        if question_type == 'solve':
            return f"Solve for x: {a}x + {b} = {c}"
        else:
            d = random.randint(1, 5)
            e = random.randint(1, 10)
            return f"Simplify: {a}x + {b} + {d}x - {e}"
    
    def _generate_answer(self, topic):
        """Generate placeholder answer"""
        import random
        if topic == 'fractions':
            num = random.randint(1, 20)
            den = random.randint(2, 20)
            return f"{num}/{den}"
        else:
            return str(random.randint(1, 20))
    
    def _generate_hint(self, topic, difficulty):
        """Generate hint based on topic and difficulty"""
        hints = {
            'fractions': {
                'Beginner': 'Remember to find a common denominator first. Think of splitting the same pizza into equal slices.',
                'Intermediate': 'Find the LCD (Least Common Denominator) and convert both fractions before operating.',
                'Advanced': 'Consider cross-multiplication or factor the denominators to find the LCM.'
            },
            'algebra': {
                'Beginner': 'To isolate x, perform the opposite operation on both sides. What you do to one side, do to the other!',
                'Intermediate': 'Combine like terms first, then use inverse operations to solve for the variable.',
                'Advanced': 'Look for common factors and apply distributive property. Consider factoring if needed.'
            }
        }
        return hints.get(topic, {}).get(difficulty, 'Think about the problem step by step.')
    
    def _generate_explanation(self, topic):
        """Generate explanation based on topic"""
        explanations = {
            'fractions': 'Step 1: Find common denominator. Step 2: Convert fractions. Step 3: Perform operation. Step 4: Simplify result.',
            'algebra': 'Step 1: Simplify both sides. Step 2: Move variables to one side. Step 3: Move constants to other side. Step 4: Solve for variable.'
        }
        return explanations.get(topic, 'Follow the standard mathematical procedures.')
    
    def run_full_preprocessing(self):
        """Run complete preprocessing pipeline"""
        print("="*50)
        print("ASSISTMENTS DATA PREPROCESSING")
        print("="*50)
        
        try:
            self.load_and_clean_data()
            self.filter_math_topics()
            self.assign_difficulty_levels()
            self.create_student_profiles()
            self.create_questions_from_problems()
            
            print("\n" + "="*50)
            print("PREPROCESSING COMPLETE!")
            print("="*50)
            
            # Save preprocessed data
            output_path = 'data/assistments_preprocessed.csv'
            self.df.to_csv(output_path, index=False)
            print(f"\nPreprocessed data saved to: {output_path}")
            
            # Summary statistics
            print("\n" + "="*50)
            print("SUMMARY STATISTICS")
            print("="*50)
            print(f"Total records processed: {len(self.df)}")
            print(f"Total students: {self.df['user_id'].nunique()}")
            print(f"Total unique problems: {self.df['problem_id'].nunique()}")
            print(f"\nTopic breakdown:")
            print(self.df['topic'].value_counts())
            print(f"\nDifficulty breakdown:")
            print(self.df['difficulty'].value_counts())
            
        except Exception as e:
            print(f"\n❌ ERROR: {str(e)}")
            import traceback
            traceback.print_exc()

# Run preprocessing
if __name__ == "__main__":
    preprocessor = DataPreprocessor('data/assistments_data.csv')
    preprocessor.run_full_preprocessing()
