# src/gamification.py
"""
Gamification System - Badges, Streaks, Achievements
Priority 2 Feature
"""
from datetime import datetime, timedelta
from database import db

class GamificationEngine:
    def __init__(self):
        self.badges = {
            'first_steps': {
                'name': '🎯 First Steps',
                'description': 'Complete your first question',
                'requirement': lambda stats: stats['total_questions'] >= 1
            },
            'quick_learner': {
                'name': '⚡ Quick Learner',
                'description': 'Answer 5 questions in under 20 seconds each',
                'requirement': lambda stats: stats.get('quick_answers', 0) >= 5
            },
            'perfect_ten': {
                'name': '💯 Perfect Ten',
                'description': 'Get 10 questions correct in a row',
                'requirement': lambda stats: stats.get('streak_current', 0) >= 10
            },
            'century_club': {
                'name': '💯 Century Club',
                'description': 'Complete 100 questions',
                'requirement': lambda stats: stats['total_questions'] >= 100
            },
            'accuracy_ace': {
                'name': '🎯 Accuracy Ace',
                'description': 'Maintain 90%+ accuracy over 20 questions',
                'requirement': lambda stats: stats['total_questions'] >= 20 and stats['overall_accuracy'] >= 0.90
            },
            'topic_master_fractions': {
                'name': '🔢 Fraction Master',
                'description': 'Achieve 85%+ mastery in fractions',
                'requirement': lambda stats: stats.get('fractions_mastery', 0) >= 85
            },
            'topic_master_algebra': {
                'name': '📐 Algebra Master',
                'description': 'Achieve 85%+ mastery in algebra',
                'requirement': lambda stats: stats.get('algebra_mastery', 0) >= 85
            },
            'week_warrior': {
                'name': '📅 Week Warrior',
                'description': 'Practice 5 days in a row',
                'requirement': lambda stats: stats.get('streak_days', 0) >= 5
            },
            'no_hints_needed': {
                'name': '🧠 No Hints Needed',
                'description': 'Complete 20 questions without using hints',
                'requirement': lambda stats: stats.get('no_hint_streak', 0) >= 20
            },
            'advanced_explorer': {
                'name': '🚀 Advanced Explorer',
                'description': 'Complete 25 advanced questions',
                'requirement': lambda stats: stats.get('advanced_completed', 0) >= 25
            }
        }
    
    def check_new_badges(self, student_id):
        """Check if student earned any new badges"""
        student = db.get_student(student_id)
        
        if not student:
            return []
        
        # Get current badges
        earned_badges = set(student.get('badges', []))
        
        # Calculate stats
        stats = self._calculate_stats(student_id)
        
        # Check each badge
        new_badges = []
        
        for badge_id, badge_info in self.badges.items():
            if badge_id not in earned_badges:
                if badge_info['requirement'](stats):
                    new_badges.append({
                        'id': badge_id,
                        'name': badge_info['name'],
                        'description': badge_info['description']
                    })
                    earned_badges.add(badge_id)
        
        # Update student badges
        if new_badges:
            db.update_student(student_id, {'badges': list(earned_badges)})
        
        return new_badges
    
    def _calculate_stats(self, student_id):
        """Calculate comprehensive student stats"""
        student = db.get_student(student_id)
        attempts = db.get_recent_attempts(student_id, limit=1000)
        
        stats = {
            'total_questions': student.get('total_questions', 0),
            'total_correct': student.get('total_correct', 0),
            'overall_accuracy': student.get('overall_accuracy', 0),
            'fractions_mastery': db.get_topic_mastery(student_id, 'fractions'),
            'algebra_mastery': db.get_topic_mastery(student_id, 'algebra'),
        }
        
        # Calculate streaks
        streak_current = 0
        for attempt in attempts:
            if attempt['is_correct']:
                streak_current += 1
            else:
                break
        stats['streak_current'] = streak_current
        
        # Quick answers
        quick_answers = sum(1 for a in attempts[:20] if a.get('time_spent_seconds', 999) < 20 and a['is_correct'])
        stats['quick_answers'] = quick_answers
        
        # No hint streak
        no_hint_streak = 0
        for attempt in attempts:
            if attempt.get('hints_used', 0) == 0:
                no_hint_streak += 1
            else:
                break
        stats['no_hint_streak'] = no_hint_streak
        
        # Advanced completed
        advanced_completed = sum(1 for a in attempts if a.get('difficulty_level') == 'Advanced' and a['is_correct'])
        stats['advanced_completed'] = advanced_completed
        
        # Day streak (simplified - would need proper date tracking)
        stats['streak_days'] = student.get('streak_days', 0)
        
        return stats
    
    def calculate_xp(self, is_correct, difficulty, time_spent, hints_used):
        """Calculate XP points for an attempt"""
        if not is_correct:
            return 5  # Consolation points
        
        # Base points by difficulty
        base_points = {
            'Beginner': 10,
            'Intermediate': 20,
            'Advanced': 35
        }
        
        xp = base_points.get(difficulty, 10)
        
        # Speed bonus
        if time_spent < 15:
            xp += 10
        elif time_spent < 30:
            xp += 5
        
        # No hints bonus
        if hints_used == 0:
            xp += 5
        
        return xp
    
    def get_level(self, total_xp):
        """Calculate level from total XP"""
        # Level formula: level = sqrt(XP / 100)
        import math
        level = int(math.sqrt(total_xp / 100)) + 1
        return min(level, 50)  # Cap at level 50
    
    def get_xp_for_next_level(self, current_level):
        """Get XP needed for next level"""
        return (current_level ** 2) * 100

# Global instance
gamification = GamificationEngine()
