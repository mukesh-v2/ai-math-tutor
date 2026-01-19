"""
MCQ Generator - Creates multiple choice options for questions
"""

import random
from fractions import Fraction
import re

class MCQGenerator:
    """Generate MCQ options for math questions"""
    
    def generate_mcq_options(self, question, topic):
        """
        Generate 4 MCQ options with 1 correct answer
        
        Args:
            question: Question dict with question_text and correct_answer
            topic: Topic name (fractions, algebra, etc.)
        
        Returns:
            dict with 'options' (list of 4 options) and shuffled order
        """
        correct_answer = str(question['correct_answer'])
        
        if topic == 'fractions':
            options = self._generate_fraction_options(correct_answer)
        elif topic == 'algebra':
            options = self._generate_algebra_options(correct_answer)
        else:
            options = self._generate_generic_options(correct_answer)
        
        # Ensure correct answer is included
        if correct_answer not in options:
            options[0] = correct_answer
        
        # Shuffle options
        random.shuffle(options)
        
        return {
            'options': options,
            'correct_answer': correct_answer
        }
    
    def _generate_fraction_options(self, correct_answer):
        """Generate wrong options for fraction answers"""
        try:
            correct_frac = Fraction(correct_answer)
            options = [correct_answer]
            
            # Generate wrong options
            # Option 1: Add 1 to numerator
            wrong1 = Fraction(correct_frac.numerator + 1, correct_frac.denominator)
            options.append(str(wrong1))
            
            # Option 2: Subtract 1 from numerator
            wrong2 = Fraction(max(1, correct_frac.numerator - 1), correct_frac.denominator)
            options.append(str(wrong2))
            
            # Option 3: Different denominator
            wrong3 = Fraction(correct_frac.numerator, correct_frac.denominator + 1)
            options.append(str(wrong3))
            
            return options[:4]
            
        except:
            return [correct_answer, "1/2", "1/3", "2/3"]
    
    def _generate_algebra_options(self, correct_answer):
        """Generate wrong options for algebra answers"""
        try:
            # Parse the correct answer
            match = re.search(r'([+-]?\d*)x?\s*([+-]?\d*)', correct_answer)
            if match:
                options = [correct_answer]
                
                # Extract coefficient and constant if present
                coef_match = re.search(r'([+-]?\d*)x', correct_answer)
                const_match = re.search(r'([+-]?\d+)(?!x)', correct_answer)
                
                if coef_match:
                    coef = coef_match.group(1)
                    if coef in ['', '+']:
                        coef_val = 1
                    elif coef == '-':
                        coef_val = -1
                    else:
                        coef_val = int(coef)
                    
                    const_val = int(const_match.group(1)) if const_match else 0
                    
                    # Generate variations
                    wrong1 = f"{coef_val + 1}x{const_val:+d}" if const_val else f"{coef_val + 1}x"
                    wrong2 = f"{coef_val - 1}x{const_val:+d}" if const_val else f"{coef_val - 1}x"
                    wrong3 = f"{coef_val}x{const_val + 1:+d}" if const_val else f"{coef_val}x+1"
                    
                    options.extend([wrong1, wrong2, wrong3])
                    return options[:4]
                else:
                    # Just a number
                    num = int(correct_answer)
                    options.extend([str(num + 1), str(num - 1), str(num + 2)])
                    return options[:4]
            
            return [correct_answer, "x", "2x", "x+1"]
            
        except:
            return [correct_answer, "x", "2x+1", "x-1"]
    
    def _generate_generic_options(self, correct_answer):
        """Generate generic wrong options"""
        try:
            # If numeric
            num = float(correct_answer)
            return [
                correct_answer,
                str(num + 1),
                str(num - 1),
                str(num * 2)
            ]
        except:
            # String answer
            return [correct_answer, "Option A", "Option B", "Option C"]

# Global instance
mcq_generator = MCQGenerator()
