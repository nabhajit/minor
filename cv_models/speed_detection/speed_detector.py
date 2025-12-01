"""
STAGE 2: Speed Detection Module with Object Tracking
Detects vehicles and estimates their speed
"""

from ultralytics import YOLO
import cv2
import numpy as np
from typing import Dict, List, Tuple
from collections import defaultdict
import time
import logging


class SpeedDetector:
    """Vehicle speed detection using YOLO + tracking"""
    
    def __init__(self, model_path: str, speed_threshold: float = 60,
                 pixel_to_meter_ratio: float = 0.05, fps: float = 30):
        """
        Initialize speed detector
        
        Args:
            model_path: Path to YOLO model
            speed_threshold: Speed limit in km/h
            pixel_to_meter_ratio: Calibration ratio for distance
            fps: Video frame rate
        """
        self.speed_threshold = speed_threshold
        self.pixel_to_meter_ratio = pixel_to_meter_ratio
        self.fps = fps
        self.logger = logging.getLogger(__name__)
        
        try:
            self.model = YOLO(model_path)
            self.logger.info(f"✓ Speed detection model loaded: {model_path}")
        except Exception as e:
            self.logger.warning(f"Using YOLOv8n for demo: {e}")
            self.model = YOLO('yolov8n.pt')
        
        # Vehicle classes from COCO dataset
        # Note: Auto rickshaws not in COCO, will be detected as motorcycle/car
        self.vehicle_classes = {
            1: 'bicycle',
            2: 'car',
            3: 'motorcycle/rickshaw',  # Motorcycles and auto rickshaws
            5: 'bus',
            7: 'truck'
        }
        
        # Speed thresholds by vehicle type (km/h)
        self.speed_thresholds = {
            'bicycle': 25,              # Bicycles
            'car': speed_threshold,
            'motorcycle': 50,           # Motorcycles
            'auto-rickshaw': 45,        # Auto rickshaws
            'bus': 50,
            'truck': 50
        }
        
        # Tracking data
        self.track_history = defaultdict(lambda: {
            'positions': [],
            'timestamps': [],
            'speeds': []
        })
        
        self.overspeed_count = 0
        
    def detect_and_track(self, frame: np.ndarray) -> Tuple[np.ndarray, List[Dict]]:
        """
        Detect vehicles and track their movement
        
        Args:
            frame: Input video frame
            
        Returns:
            Tuple of (annotated frame, list of tracked vehicles)
        """
        # Run YOLO with tracking - include all vehicles including bikes
        results = self.model.track(frame, persist=True, verbose=False,
                                  classes=[1, 2, 3, 5, 7], conf=0.1)  # bicycle, car, motorcycle, bus, truck
        
        tracked_vehicles = []
        annotated_frame = frame.copy()
        current_time = time.time()
        
        for result in results:
            if result.boxes is None or result.boxes.id is None:
                continue
                
            boxes = result.boxes
            
            for box in boxes:
                # Extract data
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                track_id = int(box.id[0])
                confidence = float(box.conf[0])
                class_id = int(box.cls[0])
                
                vehicle_type = self.vehicle_classes.get(class_id, 'vehicle')
                
                # Detect bicycles (class 1)
                if class_id == 1:
                    vehicle_type = 'bicycle'
                
                # Detect auto rickshaws vs motorcycles (class 3)
                elif class_id == 3:
                    width = x2 - x1
                    height = y2 - y1
                    aspect_ratio = width / height if height > 0 else 0
                    
                    # Auto rickshaws are typically wider (aspect > 1.2)
                    # Motorcycles/bikes are narrower (aspect < 1.0)
                    if aspect_ratio > 1.1 or width > 120:
                        vehicle_type = 'auto-rickshaw'
                    else:
                        vehicle_type = 'motorcycle'
                
                # Calculate center point
                center_x = (x1 + x2) // 2
                center_y = (y1 + y2) // 2
                center = (center_x, center_y)
                
                # Update tracking history
                self.track_history[track_id]['positions'].append(center)
                self.track_history[track_id]['timestamps'].append(current_time)
                
                # Keep only recent history (last 30 frames)
                if len(self.track_history[track_id]['positions']) > 30:
                    self.track_history[track_id]['positions'].pop(0)
                    self.track_history[track_id]['timestamps'].pop(0)
                
                # Calculate speed if enough data
                speed = 0
                is_overspeeding = False
                
                if len(self.track_history[track_id]['positions']) >= 5:  # Need 5+ frames
                    speed = self._calculate_speed(track_id)
                    self.track_history[track_id]['speeds'].append(speed)
                    
                    # Check overspeeding based on vehicle type
                    vehicle_speed_limit = self.speed_threshold
                    if vehicle_type == 'bicycle':
                        vehicle_speed_limit = 25
                    elif vehicle_type == 'motorcycle':
                        vehicle_speed_limit = 50
                    elif vehicle_type == 'auto-rickshaw':
                        vehicle_speed_limit = 45
                    elif vehicle_type in ['bus', 'truck']:
                        vehicle_speed_limit = 50
                    
                    is_overspeeding = speed > vehicle_speed_limit
                    if is_overspeeding:
                        self.overspeed_count += 1
                
                # Color coding based on vehicle type and speed
                if is_overspeeding:
                    color = (0, 0, 255)  # Red - overspeeding
                elif vehicle_type == 'bicycle':
                    color = (255, 255, 0)  # Cyan - bicycle
                elif vehicle_type in ['auto-rickshaw', 'motorcycle']:
                    color = (0, 255, 255)  # Yellow - two/three wheelers
                else:
                    color = (0, 255, 0)  # Green - normal vehicles
                
                # Draw bounding box
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                
                # Draw trajectory
                positions = self.track_history[track_id]['positions']
                for i in range(1, len(positions)):
                    cv2.line(annotated_frame, positions[i-1], positions[i], color, 2)
                
                # Label with speed
                label = f"ID:{track_id} {vehicle_type} {speed:.1f}km/h"
                label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                cv2.rectangle(annotated_frame, (x1, y1 - label_size[1] - 10),
                            (x1 + label_size[0], y1), color, -1)
                cv2.putText(annotated_frame, label, (x1, y1 - 5),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                # Store vehicle data
                vehicle_data = {
                    'track_id': track_id,
                    'bbox': [x1, y1, x2, y2],
                    'center': center,
                    'vehicle_type': vehicle_type,
                    'speed': speed,
                    'overspeeding': is_overspeeding,
                    'confidence': confidence
                }
                tracked_vehicles.append(vehicle_data)
        
        return annotated_frame, tracked_vehicles
    
    def _calculate_speed(self, track_id: int) -> float:
        """
        Calculate speed for a tracked vehicle with perspective correction
        
        Args:
            track_id: Vehicle tracking ID
            
        Returns:
            Speed in km/h
        """
        positions = self.track_history[track_id]['positions']
        timestamps = self.track_history[track_id]['timestamps']
        
        if len(positions) < 5:  # Need more frames for stable speed
            return 0.0
        
        # Use average over last 10 frames for smoother speed
        window_size = min(10, len(positions))
        
        # Calculate distance in pixels over window
        p_start = np.array(positions[-window_size])
        p_end = np.array(positions[-1])
        pixel_distance = np.linalg.norm(p_end - p_start)
        
        # Calculate time difference over window
        time_diff = timestamps[-1] - timestamps[-window_size]
        
        if time_diff == 0 or pixel_distance < 5:  # Ignore very small movements
            return 0.0
        
        # PERSPECTIVE CORRECTION: Objects lower in frame are closer to camera
        # Get Y position (vertical) - higher Y = lower in image = closer to camera
        avg_y = (p_start[1] + p_end[1]) / 2
        
        # Assume frame height around 1080 (or get from frame)
        # Normalize Y position (0 = top, 1 = bottom)
        # For 1080p: bottom half (y > 540) needs more correction
        
        # Apply perspective scaling factor
        # Objects at bottom of frame: reduce pixel-to-meter ratio (they seem faster)
        # Objects at top of frame: increase pixel-to-meter ratio (they seem slower)
        perspective_factor = 1.0
        if avg_y > 720:  # Bottom third of 1080p frame
            perspective_factor = 0.3  # Reduce by 70% (bottom objects move too fast in pixels)
        elif avg_y > 540:  # Middle third
            perspective_factor = 0.5  # Reduce by 50%
        elif avg_y > 360:  # Upper-middle
            perspective_factor = 0.7  # Reduce by 30%
        else:  # Top third
            perspective_factor = 1.0  # No reduction
        
        # Calibrated ratio with perspective correction
        calibrated_ratio = self.pixel_to_meter_ratio * 10 * perspective_factor
        distance_meters = pixel_distance * calibrated_ratio
        
        # Calculate speed (m/s to km/h)
        speed_ms = distance_meters / time_diff
        speed_kmh = speed_ms * 3.6
        
        # Clamp to realistic vehicle speeds (10-120 km/h)
        speed_kmh = max(10, min(speed_kmh, 120))
        
        return speed_kmh
    
    def calculate_speed_risk(self, vehicles: List[Dict]) -> float:
        """
        Calculate overall speed risk score (0-1)
        
        Args:
            vehicles: List of tracked vehicles
            
        Returns:
            Risk score
        """
        if not vehicles:
            return 0.0
        
        overspeed_count = sum(1 for v in vehicles if v['overspeeding'])
        total_vehicles = len(vehicles)
        
        risk_score = overspeed_count / total_vehicles if total_vehicles > 0 else 0.0
        
        return risk_score
    
    def calibrate(self, known_distance_meters: float, pixel_distance: float):
        """
        Calibrate pixel-to-meter ratio
        
        Args:
            known_distance_meters: Real-world distance in meters
            pixel_distance: Corresponding distance in pixels
        """
        self.pixel_to_meter_ratio = known_distance_meters / pixel_distance
        self.logger.info(f"✓ Calibrated: {self.pixel_to_meter_ratio:.4f} m/pixel")
    
    def get_statistics(self) -> Dict:
        """Get speed detection statistics"""
        return {
            'total_overspeeds': self.overspeed_count,
            'tracked_vehicles': len(self.track_history),
            'speed_threshold': self.speed_threshold
        }
    
    def reset_counters(self):
        """Reset tracking data"""
        self.track_history.clear()
        self.overspeed_count = 0


def test_speed_detector(video_source=0, model_path='yolov8n.pt', speed_threshold=60):
    """
    Test speed detector on video stream
    
    Args:
        video_source: Video source (0 for webcam, or path to video)
        model_path: Path to YOLO model
        speed_threshold: Speed limit in km/h
    """
    print("="*70)
    print("TESTING SPEED DETECTOR")
    print("="*70)
    
    # Initialize detector
    detector = SpeedDetector(model_path, speed_threshold=speed_threshold)
    
    # Open video
    cap = cv2.VideoCapture(video_source)
    
    if not cap.isOpened():
        print("✗ Error: Cannot open video source")
        return
    
    print("✓ Press 'q' to quit")
    print("  Calibration: Adjust pixel_to_meter_ratio in config.yaml")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Detect and track
        annotated_frame, vehicles = detector.detect_and_track(frame)
        
        # Calculate risk
        risk_score = detector.calculate_speed_risk(vehicles)
        
        # Display info
        info_text = [
            f"Vehicles: {len(vehicles)}",
            f"Speed Risk: {risk_score:.2f}",
            f"Threshold: {detector.speed_threshold} km/h"
        ]
        
        y_pos = 30
        for text in info_text:
            cv2.putText(annotated_frame, text, (10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            y_pos += 35
        
        # Display
        cv2.imshow('Speed Detection', annotated_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    # Statistics
    stats = detector.get_statistics()
    print(f"\n✓ Detection completed!")
    print(f"  Overspeeding violations: {stats['total_overspeeds']}")
    print(f"  Vehicles tracked: {stats['tracked_vehicles']}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run Speed Detection")
    parser.add_argument('--video_path', type=str, required=True, help='Path to the video file.')
    parser.add_argument('--model_path', type=str, required=True, help='Path to the YOLOv8 model file.')
    parser.add_argument('--speed_threshold', type=int, default=60, help='Speed threshold in km/h.')
    
    args = parser.parse_args()

    test_speed_detector(
        video_source=args.video_path,
        model_path=args.model_path,
        speed_threshold=args.speed_threshold
    )
