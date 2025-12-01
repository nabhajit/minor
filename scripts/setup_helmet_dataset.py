"""
Helper script to download and setup helmet detection dataset
"""

import os
from pathlib import Path

print("="*70)
print("HELMET DETECTION DATASET SETUP")
print("="*70)

print("\n📦 You need a helmet detection dataset to train the model.")
print("\n🔍 Recommended Sources:")
print("\n1. ROBOFLOW UNIVERSE (Easiest)")
print("   - Go to: https://universe.roboflow.com")
print("   - Search: 'helmet detection'")
print("   - Download in YOLOv8 format")
print("   - Example: 'Helmet Detection Computer Vision Project'")

print("\n2. KAGGLE")
print("   - Search: 'helmet detection dataset'")
print("   - Popular: 'Motorcycle Helmet Detection'")

print("\n3. CUSTOM COLLECTION")
print("   - Collect images of riders")
print("   - Annotate with Roboflow/LabelImg")
print("   - Export as YOLO format")

print("\n" + "="*70)
print("DATASET STRUCTURE REQUIRED:")
print("="*70)

structure = """
datasets/helmet_dataset/
├── train/
│   ├── images/         # Training images (.jpg, .png)
│   └── labels/         # YOLO labels (.txt)
├── val/
│   ├── images/         # Validation images
│   └── labels/         # YOLO labels
└── data.yaml           # Dataset configuration

data.yaml format:
-------------------
path: datasets/helmet_dataset
train: train/images
val: val/images
nc: 2                   # number of classes
names: ['helmet', 'no_helmet']
"""

print(structure)

print("\n" + "="*70)
print("STEPS TO SETUP:")
print("="*70)

print("\n1. Download dataset from Roboflow/Kaggle")
print("2. Extract to: datasets/helmet_dataset/")
print("3. Verify data.yaml exists")
print("4. Open: cv_models/helmet_detection/train_helmet_model.ipynb")
print("5. Run all cells to train the model")
print("6. Wait for training (30-60 minutes depending on dataset size)")
print("7. Trained model will be saved automatically")

print("\n" + "="*70)
print("EXAMPLE: ROBOFLOW DOWNLOAD")
print("="*70)

print("""
1. Visit: https://universe.roboflow.com/roboflow-100/helmet-detection-o3xxw
2. Click "Download" button
3. Select format: "YOLOv8"
4. Download zip file
5. Extract to: datasets/helmet_dataset/
6. You're ready to train!
""")

print("="*70)
print("QUICK CHECK")
print("="*70)

dataset_path = Path("datasets/helmet_dataset")
if dataset_path.exists():
    print(f"\n✓ Dataset directory exists: {dataset_path}")
    
    train_img = dataset_path / "train" / "images"
    train_lbl = dataset_path / "train" / "labels"
    val_img = dataset_path / "val" / "images"
    val_lbl = dataset_path / "val" / "labels"
    data_yaml = dataset_path / "data.yaml"
    
    checks = {
        "Train images": train_img.exists(),
        "Train labels": train_lbl.exists(),
        "Val images": val_img.exists(),
        "Val labels": val_lbl.exists(),
        "data.yaml": data_yaml.exists()
    }
    
    for name, exists in checks.items():
        status = "✓" if exists else "✗"
        print(f"{status} {name}")
    
    if all(checks.values()):
        print("\n🎉 Dataset is ready! Run the training notebook.")
    else:
        print("\n⚠️ Some files missing. Please complete the setup.")
else:
    print(f"\n✗ Dataset directory not found: {dataset_path}")
    print("   Please download and extract a dataset first.")

print("\n" + "="*70)
print("ESTIMATED TRAINING TIME:")
print("="*70)
print("\nDataset Size    GPU         CPU")
print("500 images      15-20 min   60-90 min")
print("1000 images     30-40 min   2-3 hours")
print("2000 images     60-80 min   4-6 hours")

print("\n💡 TIP: Training on GPU (CUDA) is 4-6x faster than CPU!")
print("="*70)
