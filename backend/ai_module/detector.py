import os
import cv2
import base64
import requests
import random
from dotenv import load_dotenv
from ai_module.reflectivity import calculate_reflectivity
from ai_module.simulations import simulate_night, simulate_fog, simulate_rain

# Securely load the API Key from the .env file so it never gets exposed!
load_dotenv()
ROBOFLOW_API_KEY = os.getenv("ROBOFLOW_API_KEY")

def detect_and_evaluate(image_path):
    """
    Pass the image securely to Roboflow's API, get bounding boxes,
    crop them, run stress tests, and annotate the image.
    """
    with open(image_path, "rb") as image_file:
        img_str = base64.b64encode(image_file.read()).decode("utf-8")
        
    model_endpoint = "traffic-signs-pq69p/1"
    url = f"https://detect.roboflow.com/{model_endpoint}?api_key={ROBOFLOW_API_KEY}&confidence=40&overlap=30"
    
    response = requests.post(url, data=img_str, headers={"Content-Type": "application/x-www-form-urlencoded"})
    
    if response.status_code != 200:
        raise Exception(f"Roboflow API Error: {response.text}")
        
    predictions = response.json().get("predictions", [])
    
    image = cv2.imread(image_path)
    detections = []
    
    os.makedirs("uploads/rois", exist_ok=True)
    
    for idx, pred in enumerate(predictions):
        x = pred['x']
        y = pred['y']
        w = pred['width']
        h = pred['height']
        conf = pred['confidence']
        class_name = pred['class']
        
        x1 = max(0, int(x - w / 2))
        y1 = max(0, int(y - h / 2))
        x2 = min(image.shape[1], int(x + w / 2))
        y2 = min(image.shape[0], int(y + h / 2))
        
        roi = image[y1:y2, x1:x2]
        if roi.size == 0: continue
            
        roi_path = f"uploads/rois/temp_roi_{idx}.jpg"
        cv2.imwrite(roi_path, roi)
        
        # Base Reflectivity
        score, classification = calculate_reflectivity(roi_path)
        
        # Stress Test Environment Physics
        fog_path = f"uploads/rois/fog_{idx}.jpg"
        rain_path = f"uploads/rois/rain_{idx}.jpg"
        night_path = f"uploads/rois/night_{idx}.jpg"
        
        cv2.imwrite(fog_path, simulate_fog(roi))
        fog_score, _ = calculate_reflectivity(fog_path)
        
        cv2.imwrite(rain_path, simulate_rain(roi))
        rain_score, _ = calculate_reflectivity(rain_path)
        
        cv2.imwrite(night_path, simulate_night(roi))
        night_score, _ = calculate_reflectivity(night_path)
        
        # Hackathon Feature: Priority Scoring
        traffic_factor = random.randint(50, 100) 
        risk_factor = random.randint(40, 100)
        priority = int(((100 - score) * 0.5) + (traffic_factor * 0.25) + (risk_factor * 0.25))
        
        if priority > 75:
            rec = "CRITICAL: Urgent Dispatch"
            box_color = (0, 0, 255) # BGR Red
        elif priority > 50:
            rec = "MAINTENANCE: Action required next sprint"
            box_color = (0, 255, 255) # BGR Yellow
        else:
            rec = "STABLE: Monitor at next cycle"
            box_color = (0, 255, 0) # BGR Green
            
        # Draw Annotations over Image
        cv2.rectangle(image, (x1, y1), (x2, y2), box_color, 4)
        cv2.putText(image, f"{class_name} | {score}%", (x1, max(10, y1 - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.8, box_color, 3)
        cv2.putText(image, f"PRIORITY: {priority}", (x1, y2 + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, box_color, 2)
        
        detections.append({
            "bbox": [x1, y1, x2, y2],
            "confidence": conf,
            "sign_type": class_name,
            "reflectivity_score": score,
            "classification": classification,
            "sim_fog_score": round(fog_score, 1),
            "sim_rain_score": round(rain_score, 1),
            "sim_night_score": round(night_score, 1),
            "priority": priority,
            "recommendation": rec
        })
        
        # Secure cleanup to prevent disk limits
        for file_path in [roi_path, fog_path, rain_path, night_path]:
            if os.path.exists(file_path):
                os.remove(file_path)
            
    annotated_filename = image_path.replace("uploads/", "uploads/annotated_")
    cv2.imwrite(annotated_filename, image)
    
    return detections, annotated_filename
