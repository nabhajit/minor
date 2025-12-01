"""
Example script to train pothole detection model (segmentation)
"""

from ultralytics import YOLO
import os

def train_pothole_detector():
    """
    Train YOLOv8-seg model for pothole detection
    
    Dataset structure expected:
    datasets/pothole/
    ├── data.yaml
    ├── train/
    │   ├── images/
    │   └── labels/
    └── val/
        ├── images/
        └── labels/
        
    Note: Labels must be in YOLO segmentation format (polygon coordinates)
    """
    
    print("="*70)
    print("TRAINING POTHOLE DETECTION MODEL (SEGMENTATION)")
    print("="*70)
    
    # Check if dataset exists
    dataset_path = 'datasets/pothole/data.yaml'
    if not os.path.exists(dataset_path):
        print(f"\n⚠ Dataset not found: {dataset_path}")
        print("\nPlease prepare dataset in YOLO segmentation format:")
        print("1. Download pothole dataset from Kaggle")
        print("2. Convert annotations to YOLO segmentation format")
        print("3. Place in datasets/pothole/ folder")
        print("4. Ensure data.yaml is configured correctly")
        return
    
    # Load pretrained YOLOv8-seg model
    print("\n1. Loading YOLOv8n-seg pretrained model...")
    model = YOLO('yolov8n-seg.pt')  # Segmentation model
    
    # Train the model
    print("\n2. Starting training...")
    print("   Segmentation training requires more time than detection")
    print("   GPU is highly recommended\n")
    
    results = model.train(
        data=dataset_path,
        epochs=50,
        imgsz=640,
        batch=16,
        patience=10,
        save=True,
        project='cv_models/pothole_detection',
        name='train',
        exist_ok=True,
        pretrained=True,
        optimizer='auto',
        verbose=True,
        seed=42,
        plots=True,
        val=True
    )
    
    print("\n" + "="*70)
    print("✓ TRAINING COMPLETED!")
    print("="*70)
    print(f"\nBest model saved to: cv_models/pothole_detection/train/weights/best.pt")
    print(f"Training plots saved to: cv_models/pothole_detection/train/")
    print("\nNext steps:")
    print("1. Review training plots")
    print("2. Update config.yaml with model path")
    print("3. Test the model: python cv_models/pothole_detection/pothole_detector.py")
    
    return results


def validate_model(model_path='cv_models/pothole_detection/train/weights/best.pt'):
    """Validate trained model"""
    
    print("\n" + "="*70)
    print("VALIDATING MODEL")
    print("="*70)
    
    if not os.path.exists(model_path):
        print(f"✗ Model not found: {model_path}")
        return
    
    model = YOLO(model_path)
    
    # Validate
    results = model.val(data='datasets/pothole/data.yaml')
    
    print("\n✓ Validation completed!")
    print(f"Box mAP50: {results.box.map50:.3f}")
    print(f"Mask mAP50: {results.seg.map50:.3f}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Train pothole detection model')
    parser.add_argument('--validate', action='store_true', help='Validate model only')
    args = parser.parse_args()
    
    if args.validate:
        validate_model()
    else:
        train_pothole_detector()
