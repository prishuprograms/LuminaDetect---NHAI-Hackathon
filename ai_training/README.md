# AI Training Module - Retroreflectivity System

This module handles training the AI model to detect road signs and lane markings.

## How to Download Datasets ⬇️

You will need a labeled dataset with bounding boxes for objects such as road signs and lane markings.

### Option 1: Roboflow (Highly Recommended & Easiest)
Roboflow provides thousands of pre-annotated datasets formatted perfectly for YOLOv8.

1. Create a free account at [Roboflow Universe](https://universe.roboflow.com/)
2. Search for `Traffic Signs` or `Pavement Markings`
3. Click on a dataset -> Go to **Download Dataset**
4. Select Format: **YOLOv8**
5. Select "Show Download Code"
6. You will get a `pip` snippet like this. Run it in this directory:
```python
pip install roboflow

import roboflow
rf = roboflow.Roboflow(api_key="YOUR_PRIVATE_API_KEY")
project = rf.workspace("workspace-name").project("project-name")
dataset = project.version(1).download("yolov8")
```
7. Move the downloaded folders (`train/`, `valid/`) to `ai_training/datasets/road_signs/`.
8. Update `dataset.yaml` so the `path` point to the directories.

### Option 2: Mapillary Vistas (Large scale, Industry Standard)
1. Go to [Mapillary Vistas Download Page](https://www.mapillary.com/dataset/vistas)
2. Request access and download the ZIP files.
3. You will need to convert the polygon annotations into YOLO bounding box `.txt` formats. (There are open-source python scripts on GitHub for "Mapillary to YOLO").

## Training the Model
1. Ensure your `dataset.yaml` is correctly mapped.
2. Run the training script:
```bash
python train.py
```
3. Training results will be saved in `runs/detect/retro_signs_detector/`.
4. Grab the best weights `runs/detect/retro_signs_detector/weights/best.pt` and copy it into the `backend/ai_module/weights/` folder.
