# src/leaderboard.py
"""
Leaderboard System
Priority 2 Feature
"""
from database import db
from datetime import datetime, timedelta

class LeaderboardEngine:
    def __init__(self):
        self.leaderboard_types = ['all_time', 'weekly', 'monthly']
    
    def get_leaderboard(self, leaderboard_type='all_time', limit=10):
        """
        Get leaderboard rankings
        
        Args:
            leaderboard_type: 'all_time', 'weekly', 'monthly'
            limit: Number of top students to return
        
        Returns:
            List of student rankings
        """
        if db.use_mongodb:
            return self._get_leaderboard_mongo(leaderboard_type, limit)
        else:
            return self._get_leaderboard_local(leaderboard_type, limit)
    
    def _get_leaderboard_mongo(self, leaderboard_type, limit):
        """MongoDB implementation"""
        # For all_time, sort by total XP
        if leaderboard_type == 'all_time':
            students = list(db.students.find().sort('total_xp', -1).limit(limit))
        else:
            # For weekly/monthly, would need date filtering
            students = list(db.students.find().sort('total_xp', -1).limit(limit))
        
        return self._format_rankings(students)
    
    def _get_leaderboard_local(self, leaderboard_type, limit):
        """Local storage implementation"""
        students = sorted(
            db.students_data,
            key=lambda x: x.get('total_xp', 0),
            reverse=True
        )[:limit]
        
        return self._format_rankings(students)
    
    def _format_rankings(self, students):
        """Format student data for leaderboard display"""
        rankings = []
        
        for rank, student in enumerate(students, 1):
            rankings.append({
                'rank': rank,
                'name': student.get('name', 'Anonymous'),
                'total_xp': student.get('total_xp', 0),
                'level': self._calculate_level(student.get('total_xp', 0)),
                'accuracy': f"{student.get('overall_accuracy', 0) * 100:.1f}%",
                'total_questions': student.get('total_questions', 0),
                'badges': len(student.get('badges', []))
            })
        
        return rankings
    
    def _calculate_level(self, xp):
        """Calculate level from XP"""
        import math
        return int(math.sqrt(xp / 100)) + 1
    
    def get_student_rank(self, student_id):
        """Get specific student's rank"""
        if db.use_mongodb:
            all_students = list(db.students.find().sort('total_xp', -1))
        else:
            all_students = sorted(
                db.students_data,
                key=lambda x: x.get('total_xp', 0),
                reverse=True
            )
        
        for rank, student in enumerate(all_students, 1):
            if student['student_id'] == student_id:
                return {
                    'rank': rank,
                    'total_students': len(all_students),
                    'percentile': (1 - (rank / len(all_students))) * 100
                }
        
        return None

# Global instance
leaderboard_engine = LeaderboardEngine()
