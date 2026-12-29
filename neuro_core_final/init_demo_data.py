"""
Script to initialize demo caregiver and individual data
Run this once to set up the database with sample data
"""

from app import app, db, Caregiver, Individual, ActivityLog
from datetime import datetime, timedelta

with app.app_context():
    # Clear existing data (optional)
    # db.drop_all()
    # db.create_all()
    
    # Create demo caregiver
    caregiver = Caregiver(
        name="John Doe",
        email="caregiver@neurocore.com",
        password="password123",
        phone="9876543210"
    )
    
    db.session.add(caregiver)
    db.session.commit()
    
    # Create demo individuals
    individual1 = Individual(
        name="Rithika",
        caregiver_id=caregiver.id,
        disorder_type="Dyslexia",
        registered_at=datetime.utcnow() - timedelta(days=30)
    )
    
    individual2 = Individual(
        name="Arjun",
        caregiver_id=caregiver.id,
        disorder_type="ADHD",
        registered_at=datetime.utcnow() - timedelta(days=15)
    )
    
    db.session.add(individual1)
    db.session.add(individual2)
    db.session.commit()
    
    # Add demo activities for Rithika
    activities = [
        ActivityLog(
            individual_id=individual1.id,
            activity_type="Quiz",
            details="Dyslexia Support Quiz - Reading Assessment",
            score=85,
            timestamp=datetime.utcnow() - timedelta(days=5)
        ),
        ActivityLog(
            individual_id=individual1.id,
            activity_type="Video",
            details="Watched: Dyslexia Friendly Fonts Tutorial",
            duration_minutes=15,
            timestamp=datetime.utcnow() - timedelta(days=4)
        ),
        ActivityLog(
            individual_id=individual1.id,
            activity_type="AI Chat",
            details="Asked: How to improve reading speed?",
            timestamp=datetime.utcnow() - timedelta(days=3)
        ),
        ActivityLog(
            individual_id=individual1.id,
            activity_type="Quiz",
            details="Learning Hub - ADHD Basics Quiz",
            score=92,
            timestamp=datetime.utcnow() - timedelta(days=2)
        ),
    ]
    
    # Add demo activities for Arjun
    activities.extend([
        ActivityLog(
            individual_id=individual2.id,
            activity_type="Video",
            details="Watched: ADHD Focus Techniques",
            duration_minutes=20,
            timestamp=datetime.utcnow() - timedelta(days=7)
        ),
        ActivityLog(
            individual_id=individual2.id,
            activity_type="Quiz",
            details="ADHD Support - Executive Function Quiz",
            score=78,
            timestamp=datetime.utcnow() - timedelta(days=6)
        ),
    ])
    
    for activity in activities:
        db.session.add(activity)
    
    db.session.commit()
    
    print("✅ Demo data initialized!")
    print("Caregiver Login:")
    print("  Email: caregiver@neurocore.com")
    print("  Password: password123")
    print("\nRegistered Individuals:")
    print(f"  1. Rithika (Dyslexia)")
    print(f"  2. Arjun (ADHD)")
