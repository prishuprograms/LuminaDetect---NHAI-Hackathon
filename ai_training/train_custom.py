import os
from roboflow import Roboflow
from ultralytics import YOLO

def main():
    # Load Roboflow using the provided API Key
    print("Connecting to Roboflow...")
    rf = Roboflow(api_key="XBnGrn9aAHYfO5Xga4gj")
    
    # Using a high-quality open source traffic sign dataset
    # We use workspace "roboflow-100" and project "traffic_signs" 
    workspace = rf.workspace("roboflow-100")
    project = workspace.project("traffic-signs-x1kqr")
    
    # Note: Using try/except in case the specific project version isn't published or available
    try:
        version = project.version(1)
        print("Downloading YOLOv8 Dataset (This may take a few minutes)...")
        dataset = version.download("yolov8")
    except Exception as e:
        print(f"Direct download failed: {e}")
        # Fallback to an extremely popular generic dataset if the specific ID is blocked
        print("Falling back to another public dataset...")
        workspace = rf.workspace("david-lee-d0rhs")
        project = workspace.project("american-driving")
        version = project.version(1)
        dataset = version.download("yolov8")

    dataset_path = dataset.location + "/data.yaml"
    
    print("\nDataset Downloaded! Starting rapid YOLOv8 training.")
    print("We will train for just 3 epochs so you can see it complete quickly.")
    
    model = YOLO('yolov8n.pt')  # load a pretrained model
    
    # Train the model
    results = model.train(
        data=dataset_path,
        epochs=3, 
        imgsz=640,
        name="custom_sign_detector_mvp"
    )
    
    print("\nTraining Complete! MVP Custom Weights have been generated.")
    
    # Move the new weights to the backend folder so the web app uses them automatically!
    import shutil
    os.makedirs("../backend/ai_module/weights", exist_ok=True)
    best_weight_path = "runs/detect/custom_sign_detector_mvp/weights/best.pt"
    
    if os.path.exists(best_weight_path):
        shutil.copy(best_weight_path, "../backend/ai_module/weights/best.pt")
        print("Successfully copied best.pt to backend!")
    else:
        print("Warning: Could not find best.pt. Training might not have finished successfully.")

if __name__ == "__main__":
    main()
