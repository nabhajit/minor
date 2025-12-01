"""
STAGE 2: Pothole Detection & Severity Analysis
Uses YOLOv8-seg for segmentation and area calculation
"""

from ultralytics import YOLO
import cv2
import numpy as np
from typing import List, Dict, Tuple
import logging


class PotholeDetector:
    """YOLOv8 segmentation-based pothole detection"""
    
    def __init__(self, model_path: str, confidence_threshold: float = 0.5):
        """
        Initialize pothole detector
        
        Args:
            model_path: Path to YOLOv8-seg model
            confidence_threshold: Confidence threshold
        """
        self.confidence_threshold = confidence_threshold
        self.logger = logging.getLogger(__name__)
        
        try:
            self.model = YOLO(model_path)
            self.logger.info(f"✓ Pothole detection model loaded: {model_path}")
        except Exception as e:
            self.logger.warning(f"Using YOLOv8n-seg for demo: {e}")
            self.model = YOLO('yolov8n-seg.pt')  # Fallback to pretrained
        
        # Severity thresholds (in pixels)
        self.severity_thresholds = {
            'small': 500,
            'medium': 2000,
            'large': 5000
        }
        
        self.pothole_count = 0
        self.severity_distribution = {
            'small': 0,
            'medium': 0,
            'large': 0,
            'critical': 0
        }
        
    def detect(self, frame: np.ndarray) -> Tuple[np.ndarray, List[Dict]]:
        """
        Detect potholes and analyze severity
        
        Args:
            frame: Input image
            
        Returns:
            Tuple of (annotated frame, list of detections)
        """
        # Note: YOLOv8n-seg is trained on COCO which doesn't have potholes
        # This is a placeholder - needs custom trained model for real pothole detection
        results = self.model(frame, conf=self.confidence_threshold, verbose=False, classes=[])
        
        detections = []
        annotated_frame = frame.copy()
        
        # Since COCO doesn't have potholes, we'll show a message
        # In production, you would use a custom-trained pothole segmentation model
        cv2.putText(annotated_frame, "Pothole Detection: Requires Custom Model", 
                   (10, frame.shape[0] - 20), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.6, (255, 165, 0), 2)
        
        return annotated_frame, detections
    
    def _calculate_severity(self, area: float) -> str:
        """
        Calculate pothole severity based on area
        
        Args:
            area: Pothole area in pixels
            
        Returns:
            Severity level (small, medium, large, critical)
        """
        if area < self.severity_thresholds['small']:
            return 'small'
        elif area < self.severity_thresholds['medium']:
            return 'medium'
        elif area < self.severity_thresholds['large']:
            return 'large'
        else:
            return 'critical'
    
    def calculate_pothole_risk(self, detections: List[Dict]) -> float:
        """
        Calculate overall pothole risk score (0-1)
        
        Args:
            detections: List of pothole detections
            
        Returns:
            Risk score
        """
        if not detections:
            return 0.0
        
        # Weight severities
        severity_weights = {
            'small': 0.25,
            'medium': 0.5,
            'large': 0.75,
            'critical': 1.0
        }
        
        # Calculate weighted average
        total_weight = sum(severity_weights[d['severity']] for d in detections)
        risk_score = total_weight / len(detections) if detections else 0.0
        
        return min(risk_score, 1.0)
    
    def estimate_depth(self, mask: np.ndarray, frame: np.ndarray) -> float:
        """
        Estimate pothole depth using shadow analysis (optional advanced feature)
        
        Args:
            mask: Binary mask of pothole
            frame: Original frame
            
        Returns:
            Estimated depth ratio
        """
        # Extract masked region
        masked_region = frame[mask == 1]
        
        if len(masked_region) == 0:
            return 0.0
        
        # Convert to grayscale
        gray_values = cv2.cvtColor(masked_region.reshape(-1, 1, 3), 
                                   cv2.COLOR_BGR2GRAY).flatten()
        
        # Darker regions indicate deeper potholes
        darkness_ratio = 1 - (np.mean(gray_values) / 255.0)
        
        return darkness_ratio
    
    def get_statistics(self) -> Dict:
        """Get pothole detection statistics"""
        return {
            'total_potholes': self.pothole_count,
            'severity_distribution': self.severity_distribution.copy()
        }
    
    def reset_counters(self):
        """Reset detection counters"""
        self.pothole_count = 0
        self.severity_distribution = {k: 0 for k in self.severity_distribution}


def train_pothole_model(data_yaml: str, epochs: int = 50, img_size: int = 640):
    """
    Train YOLOv8-seg model for pothole detection
    
    Args:
        data_yaml: Path to dataset YAML file
        epochs: Number of training epochs
        img_size: Image size
    """
    print("="*70)
    print("TRAINING POTHOLE DETECTION MODEL (Segmentation)")
    print("="*70)
    
    # Load YOLOv8 segmentation model
    model = YOLO('yolov8n-seg.pt')
    
    # Train
    results = model.train(
        data=data_yaml,
        epochs=epochs,
        imgsz=img_size,
        patience=10,
        save=True,
        project='cv_models/pothole_detection',
        name='train',
        exist_ok=True
    )
    
    print("\n✓ Training completed!")
    print(f"  Best model saved to: cv_models/pothole_detection/train/weights/best.pt")
    
    return results


def test_pothole_detector(video_source=0):
    """
    Test pothole detector on video stream
    
    Args:
        video_source: Video source (0 for webcam, or path to video)
    """
    print("="*70)
    print("TESTING POTHOLE DETECTOR")
    print("="*70)
    
    # Initialize detector
    detector = PotholeDetector('cv_models/pothole_detection/weights/best.pt')
    
    # Open video
    cap = cv2.VideoCapture(video_source)
    
    if not cap.isOpened():
        print("✗ Error: Cannot open video source")
        return
    
    print("✓ Press 'q' to quit")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Detect potholes
        annotated_frame, detections = detector.detect(frame)
        
        # Calculate risk
        risk_score = detector.calculate_pothole_risk(detections)
        
        # Display info
        info_text = [
            f"Potholes: {len(detections)}",
            f"Risk Score: {risk_score:.2f}"
        ]
        
        y_pos = 30
        risk_color = (0, 255, 0) if risk_score < 0.3 else (0, 165, 255) if risk_score < 0.7 else (0, 0, 255)
        
        for text in info_text:
            cv2.putText(annotated_frame, text, (10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, risk_color, 2)
            y_pos += 35
        
        # Display severity distribution
        stats = detector.get_statistics()
        y_pos += 10
        for severity, count in stats['severity_distribution'].items():
            text = f"{severity}: {count}"
            cv2.putText(annotated_frame, text, (10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y_pos += 25
        
        cv2.imshow('Pothole Detection', annotated_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    # Statistics
    stats = detector.get_statistics()
    print(f"\n✓ Detection completed!")
    print(f"  Total potholes: {stats['total_potholes']}")
    print(f"  Severity distribution: {stats['severity_distribution']}")


if __name__ == "__main__":
    test_pothole_detector()
