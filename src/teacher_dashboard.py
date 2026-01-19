# src/teacher_dashboard.py
"""
Teacher/Parent Dashboard
Priority 3 Feature
"""
from database import db
from ai_engine import ai_engine
from gamification import gamification
from datetime import datetime
import config

class TeacherDashboard:
    def __init__(self):
        self.role = 'teacher'  # or 'parent'
    
    def get_class_overview(self, student_ids):
        """
        Get overview of multiple students
        
        Args:
            student_ids: List of student IDs to monitor
        
        Returns:
            Class analytics
        """
        students_data = []
        
        for student_id in student_ids:
            student = db.get_student(student_id)
            if student:
                metrics = db.get_performance_metrics(student_id)
                
                students_data.append({
                    'student_id': student_id,
                    'name': student['name'],
                    'email': student['email'],
                    'level': gamification.get_level(student.get('total_xp', 0)),
                    'total_xp': student.get('total_xp', 0),
                    'total_questions': student.get('total_questions', 0),
                    'accuracy': metrics['accuracy'] * 100,
                    'learner_type': student.get('learner_type', 'Average'),
                    'avg_time': metrics['avg_time'],
                    'badges': len(student.get('badges', [])),
                    'last_active': self._get_last_active(student_id)
                })
        
        # Calculate class statistics
        class_stats = self._calculate_class_stats(students_data)
        
        return {
            'total_students': len(students_data),
            'students': students_data,
            'class_statistics': class_stats,
            'alerts': self._generate_alerts(students_data)
        }
    
    def _calculate_class_stats(self, students_data):
        """Calculate aggregate class statistics"""
        if not students_data:
            return {}
        
        total_questions = sum(s['total_questions'] for s in students_data)
        avg_accuracy = sum(s['accuracy'] for s in students_data) / len(students_data)
        avg_xp = sum(s['total_xp'] for s in students_data) / len(students_data)
        
        # Learner type distribution
        learner_dist = {}
        for student in students_data:
            lt = student['learner_type']
            learner_dist[lt] = learner_dist.get(lt, 0) + 1
        
        return {
            'total_questions_class': total_questions,
            'average_accuracy': f"{avg_accuracy:.1f}%",
            'average_xp': int(avg_xp),
            'learner_distribution': learner_dist,
            'top_performer': max(students_data, key=lambda x: x['total_xp'])['name'],
            'most_improved': self._find_most_improved(students_data)
        }
    
    def _find_most_improved(self, students_data):
        """Find most improved student (simplified)"""
        # Would need historical data
        return students_data[0]['name'] if students_data else 'N/A'
    
    def _get_last_active(self, student_id):
        """Get last activity timestamp"""
        recent = db.get_recent_attempts(student_id, limit=1)
        if recent:
            timestamp = recent[0].get('timestamp', datetime.now().isoformat())
            if isinstance(timestamp, str):
                return timestamp.split('T')[0]
            return timestamp.strftime('%Y-%m-%d')
        return 'Never'
    
    def _generate_alerts(self, students_data):
        """Generate alerts for students needing attention"""
        alerts = []
        
        for student in students_data:
            # Alert for low accuracy
            if student['accuracy'] < 50:
                alerts.append({
                    'type': 'warning',
                    'student': student['name'],
                    'message': f"Low accuracy ({student['accuracy']:.1f}%) - needs support"
                })
            
            # Alert for inactivity
            if student['last_active'] == 'Never' or student['total_questions'] == 0:
                alerts.append({
                    'type': 'info',
                    'student': student['name'],
                    'message': 'No recent activity - encourage practice'
                })
            
            # Alert for high performer
            if student['accuracy'] > 90 and student['total_questions'] > 50:
                alerts.append({
                    'type': 'success',
                    'student': student['name'],
                    'message': 'Excellent performance - consider advanced challenges'
                })
        
        return alerts
    
    def get_student_detailed_report(self, student_id):
        """Get detailed report for one student"""
        student = db.get_student(student_id)
        insights = ai_engine.get_comprehensive_insights(student_id)
        
        return {
            'student_profile': {
                'name': student['name'],
                'email': student['email'],
                'learner_type': student.get('learner_type', 'Average'),
                'level': gamification.get_level(student.get('total_xp', 0))
            },
            'performance': {
                'total_questions': student.get('total_questions', 0),
                'accuracy': f"{student.get('overall_accuracy', 0) * 100:.1f}%",
                'strengths': insights['strengths'],
                'areas_to_improve': insights['areas_to_improve']
            },
            'recommendations': insights['ai_recommendations']
        }
    
    def compare_students(self, student_ids):
        """Compare multiple students"""
        comparison = []
        
        for student_id in student_ids:
            student = db.get_student(student_id)
            metrics = db.get_performance_metrics(student_id)
            
            comparison.append({
                'name': student['name'],
                'questions': student.get('total_questions', 0),
                'accuracy': f"{metrics['accuracy'] * 100:.1f}%",
                'xp': student.get('total_xp', 0),
                'level': gamification.get_level(student.get('total_xp', 0)),
                'learner_type': student.get('learner_type', 'Average')
            })
        
        return comparison

# Global instance
teacher_dashboard = TeacherDashboard()
