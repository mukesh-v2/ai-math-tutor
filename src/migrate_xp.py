# migrate_xp.py
"""
Backfill XP and Badges for Existing Student Data
Run this once to award XP for historical attempts
"""
from database import db
from gamification import gamification
from datetime import datetime

def backfill_student_xp(student_id):
    """Award XP for all past attempts"""
    print(f"\n{'='*60}")
    print(f"Backfilling XP for Student: {student_id}")
    print(f"{'='*60}\n")
    
    # Get all attempts
    attempts = db.get_recent_attempts(student_id, limit=10000)
    
    if not attempts:
        print("No attempts found.")
        return
    
    print(f"Found {len(attempts)} attempts to process...\n")
    
    total_xp = 0
    updated_count = 0
    
    for i, attempt in enumerate(attempts, 1):
        # Check if already has XP
        if attempt.get('xp_earned', 0) > 0:
            total_xp += attempt['xp_earned']
            continue
        
        # Calculate XP for this attempt
        is_correct = attempt.get('is_correct', False)
        difficulty = attempt.get('difficulty_level', 'Intermediate')
        time_spent = attempt.get('time_spent_seconds', 30)
        hints_used = attempt.get('hints_used', 0)
        
        xp = gamification.calculate_xp(is_correct, difficulty, time_spent, hints_used)
        total_xp += xp
        
        # Update attempt with XP
        if db.use_mongodb:
            # MongoDB update
            db.attempts.update_one(
                {'_id': attempt['_id']},
                {'$set': {'xp_earned': xp}}
            )
        else:
            # Local storage - find and update
            for stored_attempt in db.attempts_data:
                if (stored_attempt.get('student_id') == student_id and
                    stored_attempt.get('question_id') == attempt.get('question_id') and
                    stored_attempt.get('timestamp') == attempt.get('timestamp')):
                    stored_attempt['xp_earned'] = xp
                    break
        
        updated_count += 1
        
        if i % 10 == 0:
            print(f"Processed {i}/{len(attempts)} attempts...")
    
    # Update student's total XP
    student = db.get_student(student_id)
    old_xp = student.get('total_xp', 0)
    
    db.update_student(student_id, {'total_xp': total_xp})
    
    # Save local data if needed
    if not db.use_mongodb:
        db.save_local_data()
    
    print(f"\n{'='*60}")
    print(f"✅ XP Backfill Complete!")
    print(f"{'='*60}")
    print(f"Updated attempts: {updated_count}")
    print(f"Previous XP: {old_xp}")
    print(f"New Total XP: {total_xp}")
    print(f"XP Gained: +{total_xp - old_xp}")
    print(f"New Level: {gamification.get_level(total_xp)}")
    
    # Check for new badges
    print(f"\n{'='*60}")
    print("Checking for earned badges...")
    print(f"{'='*60}\n")
    
    new_badges = gamification.check_new_badges(student_id)
    
    if new_badges:
        print(f"🏆 Earned {len(new_badges)} badge(s):\n")
        for badge in new_badges:
            print(f"  • {badge['name']}")
            print(f"    {badge['description']}\n")
    else:
        # Force check with current stats
        student = db.get_student(student_id)
        existing_badges = student.get('badges', [])
        print(f"Already have {len(existing_badges)} badge(s)")
        
        # Try to award based on current performance
        stats = gamification._calculate_stats(student_id)
        
        potential_badges = []
        for badge_id, badge_info in gamification.badges.items():
            if badge_id not in existing_badges:
                try:
                    if badge_info['requirement'](stats):
                        potential_badges.append(badge_id)
                        print(f"  ✓ Earned: {badge_info['name']}")
                except Exception as e:
                    pass
        
        if potential_badges:
            all_badges = list(set(existing_badges + potential_badges))
            db.update_student(student_id, {'badges': all_badges})
            print(f"\n🎉 Awarded {len(potential_badges)} new badge(s)!")
    
    print(f"\n{'='*60}")
    print("Migration Complete! Restart your app to see changes.")
    print(f"{'='*60}\n")

def migrate_all_students():
    """Migrate all students in database"""
    if db.use_mongodb:
        students = list(db.students.find())
    else:
        students = db.students_data
    
    print(f"\n{'='*60}")
    print(f"MIGRATING {len(students)} STUDENTS")
    print(f"{'='*60}\n")
    
    for student in students:
        backfill_student_xp(student['student_id'])
        print("\n")

if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║         XP & BADGE MIGRATION TOOL                         ║
    ║  Awards XP and Badges for Historical Attempts             ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    # Option 1: Migrate specific student
    student_id = input("\nEnter Student ID (or 'all' for all students): ").strip()
    
    if student_id.lower() == 'all':
        confirm = input("Migrate ALL students? (yes/no): ").strip().lower()
        if confirm == 'yes':
            migrate_all_students()
        else:
            print("Migration cancelled.")
    else:
        backfill_student_xp(student_id)
    
    print("\n✅ Done! Restart the app to see your XP and badges!")
