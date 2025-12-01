"""
Example script to train helmet detection model
"""

from ultralytics import YOLO
import os

def train_helmet_detector():
    """
    Train YOLOv8 model for helmet detection
    
    Dataset structure expected:
    datasets/helmet/
    ├── data.yaml
    ├── train/
    │   ├── images/
    │   └── labels/
    └── val/
        ├── images/
        └── labels/
    """
    
    print("="*70)
    print("TRAINING HELMET DETECTION MODEL")
    print("="*70)
    
    # Check if dataset exists
    dataset_path = 'datasets/helmet/data.yaml'
    if not os.path.exists(dataset_path):
        print(f"\n⚠ Dataset not found: {dataset_path}")
        print("\nPlease prepare dataset in YOLO format:")
        print("1. Download helmet dataset from Kaggle or Roboflow")
        print("2. Place in datasets/helmet/ folder")
        print("3. Ensure data.yaml is configured correctly")
        return
    
    # Load pretrained YOLOv8 model
    print("\n1. Loading YOLOv8n pretrained model...")
    model = YOLO('yolov8n.pt')
    
    # Train the model
    print("\n2. Starting training...")
    print("   This may take several hours depending on your hardware")
    print("   GPU is highly recommended\n")
    
    results = model.train(
        data=dataset_path,
        epochs=50,              # Number of training epochs
        imgsz=640,              # Image size
        batch=16,               # Batch size (reduce if GPU memory issues)
        patience=10,            # Early stopping patience
        save=True,              # Save checkpoints
        project='cv_models/helmet_detection',  # Output directory
        name='train',           # Experiment name
        exist_ok=True,          # Overwrite existing
        pretrained=True,        # Use pretrained weights
        optimizer='auto',       # Optimizer
        verbose=True,           # Verbose output
        seed=42,                # Random seed
        deterministic=True,     # Deterministic training
        plots=True,             # Save training plots
        val=True                # Validate during training
    )
    
    print("\n" + "="*70)
    print("✓ TRAINING COMPLETED!")
    print("="*70)
    print(f"\nBest model saved to: cv_models/helmet_detection/train/weights/best.pt")
    print(f"Training plots saved to: cv_models/helmet_detection/train/")
    print("\nNext steps:")
    print("1. Review training plots")
    print("2. Update config.yaml with model path")
    print("3. Test the model: python cv_models/helmet_detection/helmet_detector.py")
    
    return results


def validate_model(model_path='cv_models/helmet_detection/train/weights/best.pt'):
    """Validate trained model"""
    
    print("\n" + "="*70)
    print("VALIDATING MODEL")
    print("="*70)
    
    if not os.path.exists(model_path):
        print(f"✗ Model not found: {model_path}")
        return
    
    model = YOLO(model_path)
    
    # Validate
    results = model.val(data='datasets/helmet/data.yaml')
    
    print("\n✓ Validation completed!")
    print(f"mAP50: {results.box.map50:.3f}")
    print(f"mAP50-95: {results.box.map:.3f}")
    

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Train helmet detection model')
    parser.add_argument('--validate', action='store_true', help='Validate model only')
    args = parser.parse_args()
    
    if args.validate:
        validate_model()
    else:
        train_helmet_detector()
