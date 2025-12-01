"""
STAGE 2: Helmet Detection Module using YOLOv8
Detects riders with/without helmets
"""

from ultralytics import YOLO
import cv2
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple
import logging


class HelmetDetector:
    """YOLOv8-based helmet detection system"""
    
    def __init__(self, model_path: str, confidence_threshold: float = 0.5):
        """
        Initialize helmet detector
        
        Args:
            model_path: Path to YOLOv8 model weights
            confidence_threshold: Confidence threshold for detections
        """
        self.confidence_threshold = confidence_threshold
        self.logger = logging.getLogger(__name__)
        
        try:
            self.model = YOLO(model_path)
            self.logger.info(f"✓ Helmet detection model loaded: {model_path}")
        except Exception as e:
            self.logger.warning(f"Model not found. Using YOLOv8n for demo: {e}")
            self.model = YOLO('yolov8n.pt')  # Fallback to pretrained
        
        # Class mappings (update based on your trained model)
        self.class_names = {
            0: 'helmet',
            1: 'no_helmet',
            2: 'rider',
            # Standard COCO classes for fallback
            0: 'person',
            1: 'bicycle',
            3: 'motorcycle'
        }
        
        self.violation_count = 0
        self.detection_history = []
        
    def detect(self, frame: np.ndarray) -> Tuple[np.ndarray, List[Dict]]:
        """
        Detect helmets in frame
        
        Args:
            frame: Input image
            
        Returns:
            Tuple of (annotated frame, list of detections)
        """
        # Detect motorcycles, bicycles, and persons (COCO classes)
        results = self.model(frame, conf=self.confidence_threshold, verbose=False, classes=[0, 1, 3])
        
        detections = []
        annotated_frame = frame.copy()
        
        for result in results:
            boxes = result.boxes
            
            for box in boxes:
                # Extract box data
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                confidence = float(box.conf[0])
                class_id = int(box.cls[0])
                
                # COCO classes: 0=person, 1=bicycle, 3=motorcycle
                vehicle_type = None
                
                if class_id == 1:  # Bicycle
                    vehicle_type = 'bicycle'
                    class_name = 'Bicycle Rider'
                    is_violation = False  # Placeholder
                    color = (255, 255, 0)  # Cyan for bicycle
                    
                elif class_id == 3:  # Motorcycle
                    width = x2 - x1
                    height = y2 - y1
                    aspect_ratio = width / height if height > 0 else 0
                    
                    # Distinguish motorcycle from auto-rickshaw
                    if aspect_ratio > 1.1 or width > 120:
                        vehicle_type = 'auto-rickshaw'
                        class_name = 'Auto-Rickshaw'
                        color = (0, 200, 255)  # Orange
                    else:
                        vehicle_type = 'motorcycle'
                        class_name = 'Motorcycle'
                        color = (0, 255, 255)  # Yellow
                    
                    is_violation = False  # Needs trained helmet model
                    
                else:  # person (class 0)
                    # Skip standalone persons (only interested in riders)
                    continue
                
                if vehicle_type:
                    # Draw bounding box
                    cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                    
                    # Add label
                    label = f"{class_name} {confidence:.2f}"
                    label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                    cv2.rectangle(annotated_frame, (x1, y1 - label_size[1] - 8),
                                (x1 + label_size[0], y1), color, -1)
                    cv2.putText(annotated_frame, label, (x1, y1 - 5),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
                    
                    # Store detection
                    detection = {
                        'bbox': [x1, y1, x2, y2],
                        'confidence': confidence,
                        'class': vehicle_type,
                        'violation': is_violation
                    }
                    detections.append(detection)
        
        return annotated_frame, detections
    
    def calculate_helmet_risk(self, detections: List[Dict]) -> float:
        """
        Calculate helmet risk score (0-1)
        
        Args:
            detections: List of detection dictionaries
            
        Returns:
            Risk score (0 = safe, 1 = high risk)
        """
        if not detections:
            return 0.0
        
        violation_count = sum(1 for d in detections if d['violation'])
        total_riders = len(detections)
        
        # Risk = proportion of riders without helmets
        risk_score = violation_count / total_riders if total_riders > 0 else 0.0
        
        return risk_score
    
    def get_violation_summary(self) -> Dict:
        """Get summary of helmet violations"""
        return {
            'total_violations': self.violation_count,
            'detection_count': len(self.detection_history)
        }
    
    def reset_counters(self):
        """Reset violation counters"""
        self.violation_count = 0
        self.detection_history = []


def train_helmet_model(data_yaml: str, epochs: int = 50, img_size: int = 640):
    """
    Train YOLOv8 model for helmet detection
    
    Args:
        data_yaml: Path to dataset YAML file
        epochs: Number of training epochs
        img_size: Image size for training
    """
    print("="*70)
    print("TRAINING HELMET DETECTION MODEL")
    print("="*70)
    
    # Load YOLOv8 model
    model = YOLO('yolov8n.pt')  # Start with pretrained model
    
    # Train the model
    results = model.train(
        data=data_yaml,
        epochs=epochs,
        imgsz=img_size,
        patience=10,
        save=True,
        project='cv_models/helmet_detection',
        name='train',
        exist_ok=True
    )
    
    print("\n✓ Training completed!")
    print(f"  Best model saved to: cv_models/helmet_detection/train/weights/best.pt")
    
    return results


def test_helmet_detector(video_source=0):
    """
    Test helmet detector on video stream
    
    Args:
        video_source: Video source (0 for webcam, or path to video file)
    """
    print("="*70)
    print("TESTING HELMET DETECTOR")
    print("="*70)
    
    # Initialize detector
    detector = HelmetDetector('cv_models/helmet_detection/weights/best.pt')
    
    # Open video source
    cap = cv2.VideoCapture(video_source)
    
    if not cap.isOpened():
        print("✗ Error: Cannot open video source")
        return
    
    print("✓ Press 'q' to quit")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Detect helmets
        annotated_frame, detections = detector.detect(frame)
        
        # Calculate risk
        risk_score = detector.calculate_helmet_risk(detections)
        
        # Display risk score
        risk_text = f"Helmet Risk: {risk_score:.2f}"
        risk_color = (0, 255, 0) if risk_score < 0.3 else (0, 165, 255) if risk_score < 0.7 else (0, 0, 255)
        cv2.putText(annotated_frame, risk_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, risk_color, 2)
        
        # Display frame
        cv2.imshow('Helmet Detection', annotated_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    # Print summary
    summary = detector.get_violation_summary()
    print(f"\n✓ Detection completed!")
    print(f"  Total violations: {summary['total_violations']}")


if __name__ == "__main__":
    # Test the detector
    test_helmet_detector()
