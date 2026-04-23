# AI-Based Automated Retroreflectivity Monitoring System

This is the complete end-to-end implementation of an AI system to measure road sign and pavement marking reflectivity. 

It provides an AI pipeline, a FastAPI backend, and an Aesthetic React-based "Digital Twin" Map interface.

## 📂 Project Structure

- `/frontend` - React Vite application (React-Leaflet Map, Tailwind/CSS variables Glassmorpism UI).
- `/backend` - FastAPI Python Server serving the SQLite database and handling OpenCV/YOLO inference.
- `/ai_training` - Scripts and configurations required to train the YOLOv8 model on custom retroreflectivity data.

---
Deployed Prototype : https://lumina-detect-nhai-hackathon.vercel.app/

## 🚀 Step-by-Step Execution Guide

### 1. Start the Backend API
You will need Python installed.
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
This runs the API at `http://localhost:8000`. It will automatically provision the `retroreflectivity.db` SQLite database and the upload directories.

### 2. Start the Frontend Dashboard
In a new terminal window:
```bash
cd frontend
npm install
npm run dev
```
Open your browser to the local URL (usually `http://localhost:5173`). You will see a beautiful dark-mode map. You can click "Upload Drone/Camera Feed" and upload an image of a road sign. The frontend will ping YOLOv8 via FastAPI, score the reflectivity, and plot it on the map.

### 3. How to Train the Custom YOLO Model
Currently, the API runs `yolov8n.pt` base model if it cannot find custom weights. To train the AI specifically on your road signs:
1. View `/ai_training/README.md` for instructions on how to download a Roboflow dataset.
2. Run `python ai_training/train.py`.
3. Take the resulting `best.pt` file from `runs/detect/...` and place it at `backend/ai_module/weights/best.pt`.
4. The system will automatically use the high-accuracy custom model on the next upload!

---

## 🌟 Suggestions for Improvement & Innovation

Now that you have the MVP, here are strategies to scale it for highway authorities:

1. **Video Feed Processing (Real-Time Edge AI):** Instead of uploading single frames, modify `backend/main.py` to accept RTMP video streams from a Dashcam. You can run YOLO inference frame-by-frame (skipping every 5th frame for performance) to passively map entire highways.
2. **LiDAR Fusion (Innovation):** If using a drone, fuse image data with LiDAR point clouds. While OpenCV handles pixel brightness, LiDAR return intensity directly correlates to physical retroreflective coating degradation!
3. **Automated Ticketing/Maintenance System:** Integrate an automated emailer or Slack bot into `main.py`. If a sign's reflectivity drops below `Poor` (score < 50), it extracts the GPS coordinate and pushes an API request to a road maintenance team's ticketing system (like Jira or ServiceNow).
4. **Cloud Deployment Architecture:** Dockerize both the frontend and backend. Deploy the frontend to Vercel/Netlify for global CDN access, and run the backend on an AWS EC2 instance equipped with an NVIDIA T4 GPU for ultra-fast YOLO inference. Use PostgreSQL instead of SQLite.
