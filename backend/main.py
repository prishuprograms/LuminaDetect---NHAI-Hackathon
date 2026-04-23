import os
from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import shutil
import uuid

import database
from ai_module.detector import detect_and_evaluate

app = FastAPI(title="Retroreflectivity Monitoring API")

# Allow Frontend CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads", exist_ok=True)
os.makedirs("ai_module/weights", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
database.Base.metadata.create_all(bind=database.engine)

@app.get("/")
def read_root():
    return {"status": "Retroreflectivity API is running"}

@app.post("/upload")
async def upload_image(
    lat: float = Form(None), 
    lng: float = Form(None), 
    file: UploadFile = File(...), 
    db: Session = Depends(database.get_db)
):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Invalid file type")
    
    file_id = str(uuid.uuid4())
    ext = file.filename.split('.')[-1]
    filename = f"{file_id}.{ext}"
    filepath = f"uploads/{filename}"
    
    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Process through AI Module
    try:
        results, annotated_path = detect_and_evaluate(filepath)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        
    main_score = 0
    classification = "Unknown"
    priority = 0
    rec = "No signs detected"
    sim_fog = 0
    sim_rain = 0
    sim_night = 0
    
    if results:
        # Just grab the worst or first priority sign
        main_score = results[0]['reflectivity_score']
        classification = results[0]['classification']
        priority = results[0]['priority']
        rec = results[0]['recommendation']
        sim_fog = results[0].get('sim_fog_score', 0)
        sim_rain = results[0].get('sim_rain_score', 0)
        sim_night = results[0].get('sim_night_score', 0)
    
    db_result = database.AnalysisResult(
        image_path=filepath,
        annotated_image_path=annotated_path if results else filepath,
        latitude=lat,
        longitude=lng,
        score=main_score,
        classification=classification,
        priority_score=priority,
        recommendation=rec,
        sim_fog_score=sim_fog,
        sim_rain_score=sim_rain,
        sim_night_score=sim_night
    )
    db.add(db_result)
    db.commit()
    db.refresh(db_result)
    
    return {
        "id": db_result.id,
        "message": "Upload successful",
        "detections": results,
        "annotated_url": f"http://localhost:8000/{db_result.annotated_image_path}",
        "lat": lat,
        "lng": lng
    }

@app.get("/results")
def get_results(db: Session = Depends(database.get_db)):
    # Return all processed items to map them
    results = db.query(database.AnalysisResult).all()
    return results
