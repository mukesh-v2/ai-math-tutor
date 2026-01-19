# src/report_generator.py
"""
Generate PDF Progress Reports - FIXED JSON Serialization
Priority 3 Feature
"""
from datetime import datetime
import json
from pathlib import Path
from database import db
from ai_engine import ai_engine
from gamification import gamification
import config

class ReportGenerator:
    def __init__(self):
        self.reports_dir = Path('reports')
        self.reports_dir.mkdir(exist_ok=True)
    
    def _serialize_datetime(self, obj):
        """Convert datetime objects to ISO format strings"""
        if isinstance(obj, datetime):
            return obj.isoformat()
        return obj
    
    def generate_progress_report(self, student_id):
        """
        Generate comprehensive progress report
        Returns: JSON report data (can be converted to PDF with external library)
        """
        student = db.get_student(student_id)
        
        if not student:
            return None
        
        # Get comprehensive data
        metrics = db.get_performance_metrics(student_id)
        insights = ai_engine.get_comprehensive_insights(student_id)
        recent_attempts = db.get_recent_attempts(student_id, limit=50)
        
        # Calculate additional metrics
        topic_performance = {}
        for topic_key, topic_name in config.TOPICS.items():
            topic_attempts = db.get_topic_attempts(student_id, topic_key)
            mastery = db.get_topic_mastery(student_id, topic_key)
            
            topic_performance[topic_name] = {
                'mastery': float(mastery),  # Ensure it's JSON serializable
                'total_attempts': len(topic_attempts),
                'correct': sum(1 for a in topic_attempts if a['is_correct']),
                'accuracy': float((sum(1 for a in topic_attempts if a['is_correct']) / len(topic_attempts) * 100) if topic_attempts else 0)
            }
        
        # Time-based analysis
        daily_performance = self._calculate_daily_performance(recent_attempts)
        
        # Difficulty progression
        difficulty_stats = self._calculate_difficulty_stats(recent_attempts)
        
        # Report structure
        report = {
            'report_metadata': {
                'student_id': student_id,
                'student_name': student['name'],
                'generated_date': datetime.now().isoformat(),  # Already string
                'report_period': '30 days',
                'report_version': '1.0'
            },
            'student_profile': {
                'name': student['name'],
                'email': student['email'],
                'grade': student.get('grade', 'N/A'),
                'learner_type': student.get('learner_type', 'Average'),
                'level': int(gamification.get_level(student.get('total_xp', 0))),
                'total_xp': int(student.get('total_xp', 0)),
                'badges_earned': len(student.get('badges', [])),
                'member_since': str(student.get('created_at', 'N/A'))
            },
            'overall_performance': {
                'total_questions': int(student.get('total_questions', 0)),
                'total_correct': int(student.get('total_correct', 0)),
                'overall_accuracy': f"{float(student.get('overall_accuracy', 0)) * 100:.1f}%",
                'average_time_per_question': f"{float(metrics['avg_time']):.1f}s",
                'average_hints_used': f"{float(metrics['avg_hints']):.2f}",
                'completion_rate': self._calculate_completion_rate(student_id)
            },
            'topic_mastery': topic_performance,
            'skill_analysis': {
                'strengths': [
                    {
                        'skill': s['skill'],
                        'mastery': f"{float(s['mastery']):.1%}",
                        'status': s['status']
                    } for s in insights['strengths']
                ],
                'areas_to_improve': [
                    {
                        'skill': a['skill'],
                        'mastery': f"{float(a['mastery']):.1%}",
                        'status': a['status']
                    } for a in insights['areas_to_improve']
                ]
            },
            'learning_insights': {
                'learner_type': insights['learner_type'],
                'learning_style': insights.get('learning_profile', {}).get('cluster_name', 'General Learner'),
                'ai_recommendations': insights['ai_recommendations'],
                'next_focus': {
                    'skill': insights['next_recommended_skill']['skill'],
                    'reason': insights['next_recommended_skill']['reason']
                }
            },
            'time_analysis': daily_performance,
            'difficulty_progression': difficulty_stats,
            'badges': [
                {
                    'id': badge_id,
                    'name': gamification.badges[badge_id]['name'],
                    'description': gamification.badges[badge_id]['description']
                } for badge_id in student.get('badges', [])
            ],
            'recent_activity': self._serialize_recent_activity(recent_attempts[:20]),
            'recommendations': {
                'study_plan': self._generate_study_plan(student_id, insights),
                'practice_suggestions': self._generate_practice_suggestions(insights),
                'goal_suggestions': self._generate_goal_suggestions(student_id, metrics)
            }
        }
        
        # Save report
        report_filename = f"progress_report_{student_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report_path = self.reports_dir / report_filename
        
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report
    
    def _serialize_recent_activity(self, attempts):
        """Serialize recent activity with datetime handling"""
        serialized = []
        
        for a in attempts:
            timestamp = a.get('timestamp', datetime.now())
            
            # Convert timestamp to string
            if isinstance(timestamp, datetime):
                timestamp_str = timestamp.isoformat()
            elif isinstance(timestamp, str):
                timestamp_str = timestamp
            else:
                timestamp_str = str(timestamp)
            
            serialized.append({
                'date': timestamp_str,
                'topic': a.get('topic', 'N/A'),
                'difficulty': a.get('difficulty_level', 'N/A'),
                'correct': bool(a['is_correct']),
                'time_spent': f"{int(a.get('time_spent_seconds', 0))}s",
                'xp_earned': int(a.get('xp_earned', 0))
            })
        
        return serialized
    
    def _calculate_daily_performance(self, attempts):
        """Calculate performance by day - FIXED"""
        daily_data = {}
        
        for attempt in attempts:
            timestamp = attempt.get('timestamp', datetime.now())
            
            # Convert to string date
            if isinstance(timestamp, datetime):
                date = timestamp.strftime('%Y-%m-%d')
            elif isinstance(timestamp, str):
                # If already string, extract date part
                if 'T' in timestamp:
                    date = timestamp.split('T')[0]
                else:
                    date = timestamp[:10] if len(timestamp) >= 10 else timestamp
            else:
                date = str(timestamp)[:10]
            
            if date not in daily_data:
                daily_data[date] = {'total': 0, 'correct': 0}
            
            daily_data[date]['total'] += 1
            if attempt['is_correct']:
                daily_data[date]['correct'] += 1
        
        # Calculate accuracy per day
        daily_performance = []
        for date, data in sorted(daily_data.items()):
            daily_performance.append({
                'date': date,
                'questions': int(data['total']),
                'correct': int(data['correct']),
                'accuracy': f"{float(data['correct'] / data['total'] * 100):.1f}%"
            })
        
        return daily_performance
    
    def _calculate_difficulty_stats(self, attempts):
        """Calculate performance by difficulty - FIXED"""
        difficulty_data = {'Beginner': [], 'Intermediate': [], 'Advanced': []}
        
        for attempt in attempts:
            diff = attempt.get('difficulty_level', 'Intermediate')
            if diff in difficulty_data:
                difficulty_data[diff].append(attempt['is_correct'])
        
        stats = {}
        for diff, results in difficulty_data.items():
            if results:
                stats[diff] = {
                    'total': int(len(results)),
                    'correct': int(sum(results)),
                    'accuracy': f"{float(sum(results) / len(results) * 100):.1f}%"
                }
            else:
                stats[diff] = {'total': 0, 'correct': 0, 'accuracy': 'N/A'}
        
        return stats
    
    def _calculate_completion_rate(self, student_id):
        """Calculate session completion rate"""
        # Simplified - would need session tracking
        return "95%"
    
    def _generate_study_plan(self, student_id, insights):
        """Generate personalized study plan - FIXED"""
        learner_type = insights['learner_type']
        next_skill = insights['next_recommended_skill']
        
        if learner_type == 'Advanced':
            return {
                'duration': '1 week',
                'focus': str(next_skill['skill']),
                'daily_goal': '15 questions',
                'difficulty_mix': '20% Intermediate, 80% Advanced',
                'strategy': 'Challenge yourself with advanced problems'
            }
        elif learner_type == 'Struggling':
            return {
                'duration': '2 weeks',
                'focus': str(next_skill['skill']),
                'daily_goal': '5 questions',
                'difficulty_mix': '80% Beginner, 20% Intermediate',
                'strategy': 'Build strong foundations with guided practice'
            }
        else:
            return {
                'duration': '10 days',
                'focus': str(next_skill['skill']),
                'daily_goal': '10 questions',
                'difficulty_mix': '30% Beginner, 50% Intermediate, 20% Advanced',
                'strategy': 'Balance practice with gradual difficulty increase'
            }
    
    def _generate_practice_suggestions(self, insights):
        """Generate practice suggestions"""
        suggestions = []
        
        for area in insights['areas_to_improve']:
            suggestions.append(f"Practice {area['skill']} - current mastery: {float(area['mastery']):.1%}")
        
        if not suggestions:
            suggestions.append("Continue maintaining your excellent performance!")
        
        return suggestions
    
    def _generate_goal_suggestions(self, student_id, metrics):
        """Generate goal suggestions"""
        goals = []
        
        accuracy = float(metrics['accuracy'])
        
        if accuracy < 0.70:
            goals.append("Achieve 70% accuracy in next 20 questions")
        elif accuracy < 0.85:
            goals.append("Achieve 85% accuracy in next 20 questions")
        else:
            goals.append("Maintain 85%+ accuracy while attempting harder questions")
        
        goals.append("Complete 50 questions this week")
        goals.append("Earn 3 new badges this month")
        
        return goals
    
    def generate_summary_report(self, student_id):
        """Generate quick summary for display"""
        student = db.get_student(student_id)
        
        if not student:
            return None
        
        metrics = db.get_performance_metrics(student_id)
        
        summary = {
            'name': student['name'],
            'level': int(gamification.get_level(student.get('total_xp', 0))),
            'total_questions': int(student.get('total_questions', 0)),
            'accuracy': f"{float(metrics['accuracy']) * 100:.1f}%",
            'badges': len(student.get('badges', [])),
            'learner_type': student.get('learner_type', 'Average')
        }
        
        return summary

# Global instance
report_generator = ReportGenerator()
