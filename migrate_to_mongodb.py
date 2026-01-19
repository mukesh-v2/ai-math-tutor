# migrate_to_mongodb.py
"""
Migrate Local Data to MongoDB Atlas
Run this ONCE to transfer all local data to cloud
"""
import json
from pathlib import Path
from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

def migrate_to_mongodb():
    """Migrate all local JSON data to MongoDB Atlas"""
    
    print("\n" + "="*60)
    print("📦 MIGRATING LOCAL DATA TO MONGODB ATLAS")
    print("="*60 + "\n")
    
    # Load MongoDB URI from .env
    mongodb_uri = os.getenv('MONGODB_URI')
    
    if not mongodb_uri or 'username' in mongodb_uri or 'password' in mongodb_uri:
        print("❌ Error: Please set MONGODB_URI in .env file")
        print("\nExample:")
        print("MONGODB_URI=mongodb+srv://user:pass@cluster0.xxxxx.mongodb.net/")
        return
    
    # Connect to MongoDB
    try:
        client = MongoClient(mongodb_uri, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        print("✅ Connected to MongoDB Atlas\n")
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return
    
    db = client['adaptive_math_tutor']
    
    # Load local data
    data_dir = Path('data')
    
    students_file = data_dir / 'students.json'
    attempts_file = data_dir / 'attempts.json'
    knowledge_states_file = data_dir / 'knowledge_states.json'
    
    # Migrate Students
    if students_file.exists():
        print("📁 Migrating students...")
        with open(students_file, 'r') as f:
            students = json.load(f)
        
        if students:
            # Clear existing data
            db.students.delete_many({})
            
            # Insert new data
            db.students.insert_many(students)
            print(f"   ✓ Migrated {len(students)} students")
        else:
            print("   ⚠️  No students to migrate")
    else:
        print("   ⚠️  students.json not found")
    
    # Migrate Attempts
    if attempts_file.exists():
        print("\n📁 Migrating attempts...")
        with open(attempts_file, 'r') as f:
            attempts = json.load(f)
        
        if attempts:
            # Clear existing data
            db.attempts.delete_many({})
            
            # Insert new data
            db.attempts.insert_many(attempts)
            print(f"   ✓ Migrated {len(attempts)} attempts")
        else:
            print("   ⚠️  No attempts to migrate")
    else:
        print("   ⚠️  attempts.json not found")
    
    # Migrate Knowledge States
    if knowledge_states_file.exists():
        print("\n📁 Migrating knowledge states...")
        with open(knowledge_states_file, 'r') as f:
            knowledge_states = json.load(f)
        
        if knowledge_states:
            # Clear existing data
            db.knowledge_states.delete_many({})
            
            # Insert new data
            db.knowledge_states.insert_many(knowledge_states)
            print(f"   ✓ Migrated {len(knowledge_states)} knowledge states")
        else:
            print("   ⚠️  No knowledge states to migrate")
    else:
        print("   ⚠️  knowledge_states.json not found")
    
    # Create indexes
    print("\n🔧 Creating indexes...")
    db.students.create_index('student_id', unique=True)
    db.students.create_index('email', unique=True)
    db.attempts.create_index('student_id')
    db.attempts.create_index([('student_id', 1), ('timestamp', -1)])
    db.knowledge_states.create_index([('student_id', 1), ('skill', 1)])
    print("   ✓ Indexes created")
    
    # Summary
    print("\n" + "="*60)
    print("✅ MIGRATION COMPLETE!")
    print("="*60)
    print(f"\nMongoDB Database: adaptive_math_tutor")
    print(f"Students: {db.students.count_documents({})}")
    print(f"Attempts: {db.attempts.count_documents({})}")
    print(f"Knowledge States: {db.knowledge_states.count_documents({})}")
    
    print("\n💡 Next Steps:")
    print("1. Update .env file with USE_MONGODB=True")
    print("2. Restart your Streamlit app")
    print("3. Backup your local data folder")
    print("\n")
    
    client.close()

if __name__ == "__main__":
    migrate_to_mongodb()
