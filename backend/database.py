from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# Switched to v2 database so it bypasses any Windows file locks on the old db!
SQLALCHEMY_DATABASE_URL = "sqlite:///./retroreflectivity_v2.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    image_path = Column(String, index=True)
    annotated_image_path = Column(String)  # Annotated Box Output
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    score = Column(Float)
    classification = Column(String)  # 'Good', 'Moderate', 'Poor'
    
    priority_score = Column(Integer)
    recommendation = Column(String)
    sim_fog_score = Column(Float)
    sim_rain_score = Column(Float)
    sim_night_score = Column(Float)
    
    timestamp = Column(DateTime, default=datetime.utcnow)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
