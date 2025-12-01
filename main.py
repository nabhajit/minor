"""
INTEGRATED ROAD SAFETY RISK INDEX SYSTEM
Main system that combines all CV models, RSRI calculation, and MQTT alerts
"""

import cv2
import sys
import time
import logging
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from cv_models.helmet_detection.helmet_detector import HelmetDetector
from cv_models.speed_detection.speed_detector import SpeedDetector
from cv_models.pothole_detection.pothole_detector import PotholeDetector
from utils.rsri_calculator import RoadSafetyRiskIndex
from mqtt_system.mqtt_publisher import MQTTPublisher
from utils.helpers import load_config, setup_logging, get_timestamp


class RoadSafetySystem:
    """Integrated Road Safety Risk Index System"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """Initialize the complete system"""
        # Load configuration
        self.config = load_config(config_path)
        self.logger = setup_logging(self.config)
        
        self.logger.info("="*70)
        self.logger.info("INITIALIZING ROAD SAFETY RISK INDEX SYSTEM")
        self.logger.info("="*70)
        
        # Initialize detection modules
        self._init_detectors()
        
        # Initialize RSRI calculator
        rsri_config = self.config['risk_index']
        self.rsri_calc = RoadSafetyRiskIndex(
            alpha=rsri_config['alpha'],
            beta=rsri_config['beta'],
            gamma=rsri_config['gamma']
        )
        
        # Initialize MQTT publisher
        mqtt_config = self.config['mqtt']
        self.mqtt_publisher = MQTTPublisher(
            broker=mqtt_config['broker'],
            port=mqtt_config['port'],
            location=self.config['project']['location']
        )
        self.mqtt_publisher.connect()
        
        # Statistics
        self.frame_count = 0
        self.start_time = time.time()
        
        self.logger.info("✓ System initialized successfully")
    
    def _init_detectors(self):
        """Initialize all detection modules"""
        # Helmet detector
        helmet_config = self.config['helmet_detection']
        self.helmet_detector = HelmetDetector(
            model_path=helmet_config['model_path'],
            confidence_threshold=helmet_config['confidence_threshold']
        )
        
        # Speed detector
        speed_config = self.config['speed_detection']
        self.speed_detector = SpeedDetector(
            model_path=speed_config['model_path'],
            speed_threshold=speed_config['speed_threshold_kmh'],
            pixel_to_meter_ratio=speed_config['pixel_to_meter_ratio'],
            fps=speed_config['fps']
        )
        
        # Pothole detector
        pothole_config = self.config['pothole_detection']
        self.pothole_detector = PotholeDetector(
            model_path=pothole_config['model_path'],
            confidence_threshold=pothole_config['confidence_threshold']
        )
    
    def process_frame(self, frame):
        """
        Process a single frame through all detection systems
        
        Args:
            frame: Input video frame
            
        Returns:
            Tuple of (annotated_frame, rsri_result)
        """
        self.frame_count += 1
        
        # 1. Helmet Detection
        helmet_frame, helmet_detections = self.helmet_detector.detect(frame)
        helmet_risk = self.helmet_detector.calculate_helmet_risk(helmet_detections)
        
        # 2. Speed Detection
        speed_frame, speed_vehicles = self.speed_detector.detect_and_track(helmet_frame)
        speed_risk = self.speed_detector.calculate_speed_risk(speed_vehicles)
        
        # 3. Pothole Detection
        final_frame, pothole_detections = self.pothole_detector.detect(speed_frame)
        pothole_risk = self.pothole_detector.calculate_pothole_risk(pothole_detections)
        
        # 4. Calculate RSRI
        rsri_result = self.rsri_calc.calculate(helmet_risk, speed_risk, pothole_risk)
        rsri_result['dominant_risk'] = self.rsri_calc.get_dominant_risk(rsri_result)
        rsri_result['recommendations'] = self.rsri_calc.get_recommendations(rsri_result)
        
        # 5. Send MQTT alerts if violations detected
        self._send_alerts(helmet_detections, speed_vehicles, pothole_detections, rsri_result)
        
        # 6. Draw RSRI overlay
        final_frame = self._draw_rsri_overlay(final_frame, rsri_result)
        
        return final_frame, rsri_result
    
    def _send_alerts(self, helmet_detections, speed_vehicles, pothole_detections, rsri_result):
        """Send MQTT alerts for detected violations"""
        # Helmet violations
        for detection in helmet_detections:
            if detection['violation']:
                self.mqtt_publisher.publish_helmet_violation({
                    'risk_level': 'High' if detection['confidence'] > 0.8 else 'Medium',
                    'confidence': detection['confidence']
                })
        
        # Speed violations
        for vehicle in speed_vehicles:
            if vehicle['overspeeding']:
                self.mqtt_publisher.publish_overspeed_alert({
                    'speed': vehicle['speed'],
                    'speed_limit': self.speed_detector.speed_threshold,
                    'vehicle_type': vehicle['vehicle_type'],
                    'track_id': vehicle['track_id']
                })
        
        # Pothole alerts
        for pothole in pothole_detections:
            if pothole['severity'] in ['large', 'critical']:
                self.mqtt_publisher.publish_pothole_alert({
                    'severity': pothole['severity'],
                    'area': pothole['area'],
                    'confidence': pothole['confidence']
                })
        
        # RSRI update (every 10 frames)
        if self.frame_count % 10 == 0:
            self.mqtt_publisher.publish_rsri_update(rsri_result)
    
    def _draw_rsri_overlay(self, frame, rsri_result):
        """Draw RSRI information overlay on frame"""
        # RSRI panel background
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (400, 250), (0, 0, 0), -1)
        frame = cv2.addWeighted(frame, 0.7, overlay, 0.3, 0)
        
        # Risk level color
        risk_colors = {
            'Safe': (0, 255, 0),
            'Low': (0, 255, 255),
            'Medium': (0, 165, 255),
            'High': (0, 0, 255),
            'Critical': (0, 0, 139)
        }
        risk_color = risk_colors.get(rsri_result['risk_level'], (255, 255, 255))
        
        # Title
        cv2.putText(frame, "ROAD SAFETY RISK INDEX", (20, 35),
                   cv2.FONT_HERSHEY_BOLD, 0.7, (255, 255, 255), 2)
        
        # RSRI Score
        rsri_text = f"RSRI: {rsri_result['rsri']:.3f}"
        cv2.putText(frame, rsri_text, (20, 70),
                   cv2.FONT_HERSHEY_BOLD, 1.0, risk_color, 2)
        
        # Risk Level
        level_text = f"Level: {rsri_result['risk_level']}"
        cv2.putText(frame, level_text, (20, 100),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, risk_color, 2)
        
        # Component scores
        y_pos = 130
        components = rsri_result['components']
        cv2.putText(frame, f"Helmet: {components['helmet_risk']:.2f}", (20, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        y_pos += 25
        cv2.putText(frame, f"Speed: {components['speed_risk']:.2f}", (20, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        y_pos += 25
        cv2.putText(frame, f"Pothole: {components['pothole_risk']:.2f}", (20, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        # Dominant risk
        y_pos += 30
        cv2.putText(frame, f"Primary: {rsri_result['dominant_risk']}", (20, y_pos),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)
        
        # FPS
        elapsed = time.time() - self.start_time
        fps = self.frame_count / elapsed if elapsed > 0 else 0
        cv2.putText(frame, f"FPS: {fps:.1f}", (frame.shape[1] - 120, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        return frame
    
    def run(self, video_source=0):
        """
        Run the complete system
        
        Args:
            video_source: Video source (0 for webcam, or path to video file)
        """
        self.logger.info(f"Starting video processing from source: {video_source}")
        
        cap = cv2.VideoCapture(video_source)
        
        if not cap.isOpened():
            self.logger.error("Failed to open video source")
            return
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        self.logger.info(f"Video: {width}x{height} @ {fps} FPS")
        self.logger.info("Press 'q' to quit, 's' to save screenshot")
        
        # Optional: Video writer
        if self.config['video'].get('save_processed', False):
            output_path = Path(self.config['video']['output_path']) / f"output_{int(time.time())}.mp4"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
        else:
            out = None
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    self.logger.info("End of video stream")
                    break
                
                # Process frame
                annotated_frame, rsri_result = self.process_frame(frame)
                
                # Save to video
                if out:
                    out.write(annotated_frame)
                
                # Display
                cv2.imshow('Road Safety Risk Index System', annotated_frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    screenshot_path = f"outputs/screenshot_{int(time.time())}.jpg"
                    cv2.imwrite(screenshot_path, annotated_frame)
                    self.logger.info(f"Screenshot saved: {screenshot_path}")
        
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        
        finally:
            # Cleanup
            cap.release()
            if out:
                out.release()
            cv2.destroyAllWindows()
            
            # Final statistics
            self._print_statistics()
    
    def _print_statistics(self):
        """Print final statistics"""
        self.logger.info("\n" + "="*70)
        self.logger.info("SYSTEM STATISTICS")
        self.logger.info("="*70)
        
        elapsed = time.time() - self.start_time
        avg_fps = self.frame_count / elapsed if elapsed > 0 else 0
        
        self.logger.info(f"Total Frames Processed: {self.frame_count}")
        self.logger.info(f"Average FPS: {avg_fps:.2f}")
        self.logger.info(f"Total Time: {elapsed:.2f}s")
        
        helmet_stats = self.helmet_detector.get_violation_summary()
        self.logger.info(f"Helmet Violations: {helmet_stats['total_violations']}")
        
        speed_stats = self.speed_detector.get_statistics()
        self.logger.info(f"Speed Violations: {speed_stats['total_overspeeds']}")
        
        pothole_stats = self.pothole_detector.get_statistics()
        self.logger.info(f"Potholes Detected: {pothole_stats['total_potholes']}")
        
        mqtt_stats = self.mqtt_publisher.get_statistics()
        self.logger.info(f"MQTT Messages Sent: {mqtt_stats['total_messages']}")
        
        avg_rsri = self.rsri_calc.calculate_average_rsri()
        trend = self.rsri_calc.get_trend()
        self.logger.info(f"Average RSRI: {avg_rsri:.3f}")
        self.logger.info(f"Risk Trend: {trend}")
        
        self.logger.info("="*70)
    
    def shutdown(self):
        """Shutdown system gracefully"""
        self.logger.info("Shutting down system...")
        self.mqtt_publisher.disconnect()
        self.logger.info("✓ System shutdown complete")


def main():
    """Main execution"""
    print("""
╔══════════════════════════════════════════════════════════════════╗
║  AI-POWERED ROAD SAFETY RISK INDEX SYSTEM                        ║
║  Helmet Detection • Speed Monitoring • Pothole Analysis          ║
║  Real-Time MQTT Alerts • Risk Index Calculation                  ║
╚══════════════════════════════════════════════════════════════════╝
    """)
    
    # Initialize system
    system = RoadSafetySystem()
    
    try:
        # Run on webcam (change to video file path if needed)
        system.run(video_source=0)
    finally:
        system.shutdown()


if __name__ == "__main__":
    main()
