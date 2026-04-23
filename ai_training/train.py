from ultralytics import YOLO

def train_model():
    """
    Train a custom YOLOv8 model for road sign detection.
    """
    # Load base model
    model = YOLO("yolov8n.pt")
    
    print("Starting training...")
    
    # Train the model
    results = model.train(
        data="dataset.yaml",
        epochs=50,       # Start with 50 epochs, increase to 100-300 based on results
        imgsz=640,       # Image size 640x640 is standard
        batch=16,        # Adjust down to 8 if you run out of GPU Memory
        device="0",      # Use 'cpu' if no Nvidia GPU is present
        name="retro_signs_detector"
    )
    
    print("Training Complete. The best weights are saved in runs/detect/retro_signs_detector/weights/best.pt")
    print("Copy best.pt into the /backend/ai_module/weights folder to use it in the API.")

if __name__ == "__main__":
    train_model()
