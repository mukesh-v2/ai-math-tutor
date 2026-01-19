# create_teacher.py
"""
Create teacher accounts automatically from TEACHER_EMAILS
"""
import os
from dotenv import load_dotenv
import sys

# Add src to path
sys.path.insert(0, 'src')

from database import db
import time

def create_teachers():
    """Create teacher accounts from TEACHER_EMAILS in .env"""
    
    load_dotenv()
    
    # Get teacher emails
    teacher_emails_str = os.getenv('TEACHER_EMAILS', '')
    
    if not teacher_emails_str:
        print("❌ No TEACHER_EMAILS found in .env file")
        return
    
    teacher_emails = [email.strip() for email in teacher_emails_str.split(',')]
    
    print("\n" + "="*60)
    print("👩‍🏫 CREATING TEACHER ACCOUNTS")
    print("="*60 + "\n")
    
    for email in teacher_emails:
        if not email:
            continue
        
        # Check if teacher already exists
        existing = db.get_student_by_email(email)
        
        if existing:
            print(f"✓ Teacher already exists: {email}")
            print(f"  Name: {existing['name']}")
            print(f"  Student ID: {existing['student_id']}")
        else:
            # Create teacher account
            teacher_name = email.split('@')[0].title()
            student_id = f"TEACHER_{int(time.time())}"
            grade = 12  # Default grade for teachers
            
            db.create_student(
                student_id=student_id,
                name=teacher_name,
                email=email,
                grade=grade
            )
            
            print(f"✅ Created teacher account:")
            print(f"  Email: {email}")
            print(f"  Name: {teacher_name}")
            print(f"  Student ID: {student_id}")
        
        print()
    
    print("="*60)
    print("✅ DONE! Teachers can now log in.")
    print("="*60 + "\n")

if __name__ == "__main__":
    create_teachers()
