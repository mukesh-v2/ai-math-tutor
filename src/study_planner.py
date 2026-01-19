# src/study_planner.py
"""
AI-Powered Study Planner
Priority 3 Feature
"""
from datetime import datetime, timedelta
from database import db
from ai_engine import ai_engine
import config

class StudyPlanner:
    def __init__(self):
        self.plan_duration_days = {
            'Struggling': 14,
            'Average': 10,
            'Advanced': 7
        }
    
    def generate_study_plan(self, student_id, duration_days=None):
        """
        Generate personalized study plan
        
        Args:
            student_id: Student identifier
            duration_days: Optional custom duration
        
        Returns:
            Structured study plan
        """
        student = db.get_student(student_id)
        insights = ai_engine.get_comprehensive_insights(student_id)
        
        learner_type = insights['learner_type']
        
        if duration_days is None:
            duration_days = self.plan_duration_days.get(learner_type, 10)
        
        # Determine focus areas
        focus_skills = self._identify_focus_skills(insights)
        
        # Generate daily schedule
        daily_schedule = self._generate_daily_schedule(
            student_id,
            learner_type,
            focus_skills,
            duration_days
        )
        
        # Set milestones
        milestones = self._set_milestones(student_id, duration_days)
        
        plan = {
            'plan_id': f"PLAN_{student_id}_{int(datetime.now().timestamp())}",
            'student_id': student_id,
            'student_name': student['name'],
            'learner_type': learner_type,
            'start_date': datetime.now().isoformat(),
            'end_date': (datetime.now() + timedelta(days=duration_days)).isoformat(),
            'duration_days': duration_days,
            'focus_skills': focus_skills,
            'daily_schedule': daily_schedule,
            'milestones': milestones,
            'recommended_practice_time': self._get_recommended_time(learner_type),
            'success_criteria': self._define_success_criteria(learner_type)
        }
        
        return plan
    
    def _identify_focus_skills(self, insights):
        """Identify skills that need focus"""
        focus_skills = []
        
        # Priority 1: Areas to improve
        for area in insights['areas_to_improve']:
            focus_skills.append({
                'skill': area['skill'],
                'current_mastery': area['mastery'],
                'target_mastery': 0.75,
                'priority': 'high'
            })
        
        # Priority 2: Strengthen strong areas
        for strength in insights['strengths']:
            if strength['mastery'] < 0.90:
                focus_skills.append({
                    'skill': strength['skill'],
                    'current_mastery': strength['mastery'],
                    'target_mastery': 0.90,
                    'priority': 'medium'
                })
        
        return focus_skills[:3]  # Focus on top 3
    
    def _generate_daily_schedule(self, student_id, learner_type, focus_skills, duration_days):
        """Generate day-by-day schedule"""
        schedule = []
        
        questions_per_day = {
            'Struggling': 5,
            'Average': 10,
            'Advanced': 15
        }
        
        daily_questions = questions_per_day.get(learner_type, 10)
        
        for day in range(1, duration_days + 1):
            # Rotate through focus skills
            skill_index = (day - 1) % len(focus_skills) if focus_skills else 0
            current_skill = focus_skills[skill_index] if focus_skills else {'skill': 'algebra', 'priority': 'medium'}
            
            # Determine difficulty distribution
            difficulty_mix = self._get_difficulty_mix(learner_type, day, duration_days)
            
            day_plan = {
                'day': day,
                'date': (datetime.now() + timedelta(days=day-1)).strftime('%Y-%m-%d'),
                'focus_skill': current_skill['skill'],
                'total_questions': daily_questions,
                'difficulty_distribution': difficulty_mix,
                'estimated_time': f"{daily_questions * 2} minutes",
                'goals': [
                    f"Complete {daily_questions} {current_skill['skill']} questions",
                    f"Achieve {self._get_target_accuracy(learner_type)}% accuracy"
                ]
            }
            
            schedule.append(day_plan)
        
        return schedule
    
    def _get_difficulty_mix(self, learner_type, day, total_days):
        """Get difficulty distribution for the day"""
        progress = day / total_days
        
        if learner_type == 'Struggling':
            return {
                'Beginner': int(80 - (progress * 20)),  # 80% -> 60%
                'Intermediate': int(20 + (progress * 20)),  # 20% -> 40%
                'Advanced': 0
            }
        elif learner_type == 'Advanced':
            return {
                'Beginner': 0,
                'Intermediate': int(30 - (progress * 10)),  # 30% -> 20%
                'Advanced': int(70 + (progress * 10))  # 70% -> 80%
            }
        else:  # Average
            return {
                'Beginner': int(40 - (progress * 15)),  # 40% -> 25%
                'Intermediate': 50,
                'Advanced': int(10 + (progress * 15))  # 10% -> 25%
            }
    
    def _get_target_accuracy(self, learner_type):
        """Get target accuracy for learner type"""
        targets = {
            'Struggling': 60,
            'Average': 75,
            'Advanced': 85
        }
        return targets.get(learner_type, 70)
    
    def _set_milestones(self, student_id, duration_days):
        """Set achievement milestones"""
        milestones = []
        
        # Week 1 milestone
        if duration_days >= 7:
            milestones.append({
                'day': 7,
                'title': 'Week 1 Complete',
                'criteria': 'Complete 70% of scheduled questions',
                'reward': '50 bonus XP'
            })
        
        # Midpoint milestone
        if duration_days >= 10:
            milestones.append({
                'day': duration_days // 2,
                'title': 'Halfway There',
                'criteria': 'Maintain 75%+ accuracy',
                'reward': 'Special badge'
            })
        
        # Final milestone
        milestones.append({
            'day': duration_days,
            'title': 'Plan Complete',
            'criteria': 'Complete the entire study plan',
            'reward': '200 bonus XP + Achievement Badge'
        })
        
        return milestones
    
    def _get_recommended_time(self, learner_type):
        """Get recommended daily practice time"""
        times = {
            'Struggling': '15-20 minutes',
            'Average': '20-30 minutes',
            'Advanced': '30-45 minutes'
        }
        return times.get(learner_type, '20 minutes')
    
    def _define_success_criteria(self, learner_type):
        """Define what success looks like"""
        criteria = {
            'Struggling': [
                'Complete 80% of scheduled questions',
                'Achieve 60%+ accuracy',
                'Show improvement in weak areas'
            ],
            'Average': [
                'Complete 90% of scheduled questions',
                'Achieve 75%+ accuracy',
                'Master at least one new skill'
            ],
            'Advanced': [
                'Complete 95% of scheduled questions',
                'Achieve 85%+ accuracy',
                'Master advanced level problems'
            ]
        }
        return criteria.get(learner_type, criteria['Average'])
    
    def track_plan_progress(self, student_id, plan_id):
        """Track progress on study plan"""
        # This would integrate with the database to track actual vs planned
        # Simplified version
        student = db.get_student(student_id)
        
        progress = {
            'completion_rate': '45%',
            'on_track': True,
            'days_completed': 5,
            'current_accuracy': f"{student.get('overall_accuracy', 0) * 100:.1f}%",
            'milestones_achieved': 1
        }
        
        return progress

# Global instance
study_planner = StudyPlanner()
