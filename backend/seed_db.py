import os
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random

# Import your database layout
from database import SessionLocal, AnalysisResult, Base, engine

Base.metadata.create_all(bind=engine)

def seed_database():
    db = SessionLocal()
    
    # 5 Dummy Hackathon Demo points across Indian highways
    dummy_data = [
        {"lat": 28.5355, "lng": 77.3910, "score": 92.5, "cls": "Good", "pri": 10, "rec": "STABLE: Monitor at next cycle", "fog": 88., "rain": 90., "night": 85.}, # Noida
        {"lat": 28.4595, "lng": 77.0266, "score": 45.2, "cls": "Poor", "pri": 85, "rec": "CRITICAL: Urgent Dispatch", "fog": 20., "rain": 25., "night": 15.}, # Gurgaon
        {"lat": 19.0760, "lng": 72.8777, "score": 68.4, "cls": "Moderate", "pri": 55, "rec": "MAINTENANCE: Action required next sprint", "fog": 50., "rain": 55., "night": 40.}, # Mumbai
        {"lat": 22.5726, "lng": 88.3639, "score": 38.0, "cls": "Poor", "pri": 92, "rec": "CRITICAL: Urgent Dispatch", "fog": 15., "rain": 10., "night": 5.}, # Kolkata
        {"lat": 12.9716, "lng": 77.5946, "score": 88.1, "cls": "Good", "pri": 15, "rec": "STABLE: Monitor at next cycle", "fog": 80., "rain": 82., "night": 79.}, # Blr
    ]
    
    for i, d in enumerate(dummy_data):
        entry = AnalysisResult(
            image_path=f"demo_img_{i}.jpg",
            annotated_image_path=None, # Will just omit the image in popup to avoid empty img errors
            latitude=d["lat"],
            longitude=d["lng"],
            score=d["score"],
            classification=d["cls"],
            priority_score=d["pri"],
            recommendation=d["rec"],
            sim_fog_score=d["fog"],
            sim_rain_score=d["rain"],
            sim_night_score=d["night"],
            timestamp=datetime.utcnow() - timedelta(days=random.randint(0, 5))
        )
        db.add(entry)
        
    db.commit()
    db.close()
    print("Database seeded with NHAI prototype data successfully!")

if __name__ == "__main__":
    seed_database()
