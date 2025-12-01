"""
Utility functions for the Road Safety Risk Index System
"""

import yaml
import logging
from pathlib import Path
from typing import Dict, Any, Tuple
import cv2
import numpy as np
from datetime import datetime


def load_config(config_path: str = "config/config.yaml") -> Dict[str, Any]:
    """Load configuration from YAML file"""
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config


def setup_logging(config: Dict[str, Any]) -> logging.Logger:
    """Setup logging configuration"""
    log_config = config.get('logging', {})
    log_file = log_config.get('file', 'outputs/logs/system.log')
    
    # Create log directory if it doesn't exist
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    
    logging.basicConfig(
        level=getattr(logging, log_config.get('level', 'INFO')),
        format=log_config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s'),
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)


def calculate_distance(point1: Tuple[int, int], point2: Tuple[int, int]) -> float:
    """Calculate Euclidean distance between two points"""
    return np.sqrt((point2[0] - point1[0])**2 + (point2[1] - point1[1])**2)


def pixel_to_meters(pixel_distance: float, pixel_to_meter_ratio: float) -> float:
    """Convert pixel distance to meters"""
    return pixel_distance * pixel_to_meter_ratio


def calculate_speed_kmh(distance_meters: float, time_seconds: float) -> float:
    """Calculate speed in km/h from distance and time"""
    if time_seconds == 0:
        return 0
    speed_ms = distance_meters / time_seconds
    speed_kmh = speed_ms * 3.6
    return speed_kmh


def draw_bbox(image: np.ndarray, bbox: Tuple[int, int, int, int], 
              label: str, color: Tuple[int, int, int] = (0, 255, 0), 
              thickness: int = 2) -> np.ndarray:
    """Draw bounding box and label on image"""
    x1, y1, x2, y2 = map(int, bbox)
    cv2.rectangle(image, (x1, y1), (x2, y2), color, thickness)
    
    # Add label background
    label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
    cv2.rectangle(image, (x1, y1 - label_size[1] - 10), 
                  (x1 + label_size[0], y1), color, -1)
    
    cv2.putText(image, label, (x1, y1 - 5), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    
    return image


def calculate_polygon_area(points: np.ndarray) -> float:
    """Calculate area of a polygon using Shoelace formula"""
    if len(points) < 3:
        return 0
    return 0.5 * np.abs(np.dot(points[:, 0], np.roll(points[:, 1], 1)) - 
                        np.dot(points[:, 1], np.roll(points[:, 0], 1)))


def get_severity_level(value: float, thresholds: Dict[str, float]) -> str:
    """Determine severity level based on thresholds"""
    if value < thresholds['low']:
        return 'Low'
    elif value < thresholds['medium']:
        return 'Medium'
    elif value < thresholds['high']:
        return 'High'
    else:
        return 'Critical'


def get_timestamp() -> str:
    """Get current timestamp in ISO format"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def create_output_dirs(config: Dict[str, Any]) -> None:
    """Create all necessary output directories"""
    dirs = [
        'outputs/logs',
        'outputs/data_analysis',
        'outputs/processed_videos',
        'outputs/alerts',
        'outputs/reports'
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)


def resize_frame(frame: np.ndarray, width: int = 1280, height: int = 720) -> np.ndarray:
    """Resize frame to specified dimensions"""
    return cv2.resize(frame, (width, height))


def calculate_fps(prev_time: float, current_time: float) -> float:
    """Calculate FPS from time difference"""
    time_diff = current_time - prev_time
    if time_diff > 0:
        return 1.0 / time_diff
    return 0.0


class VideoWriter:
    """Context manager for video writing"""
    
    def __init__(self, output_path: str, fps: float, frame_size: Tuple[int, int]):
        self.output_path = output_path
        self.fps = fps
        self.frame_size = frame_size
        self.writer = None
        
    def __enter__(self):
        Path(self.output_path).parent.mkdir(parents=True, exist_ok=True)
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.writer = cv2.VideoWriter(self.output_path, fourcc, self.fps, self.frame_size)
        return self.writer
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.writer:
            self.writer.release()
