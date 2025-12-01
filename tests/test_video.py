"""
Quick test script for road.mp4
Tests helmet detection, speed detection, and pothole detection on your video
"""

import cv2
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from cv_models.helmet_detection.helmet_detector import HelmetDetector
from cv_models.speed_detection.speed_detector import SpeedDetector
from cv_models.pothole_detection.pothole_detector import PotholeDetector
from utils.rsri_calculator import RoadSafetyRiskIndex


def test_video(video_path="data/road.mp4"):
    """Test your road.mp4 video with all detection modules"""
    
    print("="*70)
    print("TESTING road.mp4 WITH ALL DETECTION MODULES")
    print("="*70)
    
    # Check if video exists
    if not Path(video_path).exists():
        print(f"\n✗ Video file not found: {video_path}")
        print("  Please ensure road.mp4 is in the project root directory")
        return
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"\n✗ Cannot open video: {video_path}")
        return
    
    # Get video properties
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps if fps > 0 else 0
    
    print(f"\n✓ Video loaded successfully!")
    print(f"  Resolution: {width}x{height}")
    print(f"  FPS: {fps:.2f}")
    print(f"  Total Frames: {total_frames}")
    print(f"  Duration: {duration:.2f} seconds")
    
    # Initialize detectors
    print(f"\n📦 Initializing detection modules...")
    try:
        helmet_detector = HelmetDetector('yolov8n.pt', confidence_threshold=0.3)
        print("  ✓ Helmet detector ready")
    except Exception as e:
        print(f"  ⚠ Helmet detector: {e}")
        helmet_detector = None
    
    try:
        speed_detector = SpeedDetector('yolov8n.pt', speed_threshold=60)
        print("  ✓ Speed detector ready")
    except Exception as e:
        print(f"  ⚠ Speed detector: {e}")
        speed_detector = None
    
    try:
        pothole_detector = PotholeDetector('yolov8n-seg.pt', confidence_threshold=0.3)
        print("  ✓ Pothole detector ready")
    except Exception as e:
        print(f"  ⚠ Pothole detector: {e}")
        pothole_detector = None
    
    # RSRI calculator
    rsri_calc = RoadSafetyRiskIndex(alpha=0.35, beta=0.40, gamma=0.25)
    print("  ✓ RSRI calculator ready")
    
    print(f"\n🎬 Processing video...")
    print(f"  Press 'q' to quit")
    print(f"  Press 's' to save screenshot")
    print(f"  Press SPACE to pause/resume")
    
    frame_count = 0
    paused = False
    
    while True:
        if not paused:
            ret, frame = cap.read()
            if not ret:
                print("\n✓ End of video reached")
                break
            
            frame_count += 1
            
            # Process frame through detectors
            processed_frame = frame.copy()
            
            # Helmet detection
            helmet_risk = 0.0
            if helmet_detector:
                try:
                    processed_frame, helmet_detections = helmet_detector.detect(processed_frame)
                    helmet_risk = helmet_detector.calculate_helmet_risk(helmet_detections)
                except:
                    pass
            
            # Speed detection
            speed_risk = 0.0
            if speed_detector:
                try:
                    processed_frame, vehicles = speed_detector.detect_and_track(processed_frame)
                    speed_risk = speed_detector.calculate_speed_risk(vehicles)
                except:
                    pass
            
            # Pothole detection
            pothole_risk = 0.0
            if pothole_detector:
                try:
                    processed_frame, potholes = pothole_detector.detect(processed_frame)
                    pothole_risk = pothole_detector.calculate_pothole_risk(potholes)
                except:
                    pass
            
            # Calculate RSRI
            rsri_result = rsri_calc.calculate(helmet_risk, speed_risk, pothole_risk)
            
            # Draw info overlay
            info_y = 30
            cv2.putText(processed_frame, f"Frame: {frame_count}/{total_frames}", 
                       (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            info_y += 35
            
            cv2.putText(processed_frame, f"RSRI: {rsri_result['rsri']:.3f} ({rsri_result['risk_level']})", 
                       (10, info_y), cv2.FONT_HERSHEY_DUPLEX, 0.8, (0, 255, 255), 2)
            info_y += 40
            
            cv2.putText(processed_frame, f"Helmet Risk: {helmet_risk:.2f}", 
                       (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            info_y += 30
            
            cv2.putText(processed_frame, f"Speed Risk: {speed_risk:.2f}", 
                       (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            info_y += 30
            
            cv2.putText(processed_frame, f"Pothole Risk: {pothole_risk:.2f}", 
                       (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Display
        cv2.imshow('Road Safety Detection - road.mp4', processed_frame)
        
        # Handle keyboard
        key = cv2.waitKey(1 if not paused else 0) & 0xFF
        
        if key == ord('q'):
            print("\n⏹ Stopped by user")
            break
        elif key == ord('s'):
            screenshot_name = f"outputs/screenshot_frame_{frame_count}.jpg"
            cv2.imwrite(screenshot_name, processed_frame)
            print(f"\n📸 Screenshot saved: {screenshot_name}")
        elif key == ord(' '):
            paused = not paused
            status = "PAUSED" if paused else "RESUMED"
            print(f"\n⏸ {status}")
    
    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    
    # Statistics
    print("\n" + "="*70)
    print("VIDEO PROCESSING COMPLETED")
    print("="*70)
    print(f"Total Frames Processed: {frame_count}")
    
    if helmet_detector:
        stats = helmet_detector.get_violation_summary()
        print(f"Helmet Violations: {stats['total_violations']}")
    
    if speed_detector:
        stats = speed_detector.get_statistics()
        print(f"Speed Violations: {stats['total_overspeeds']}")
    
    if pothole_detector:
        stats = pothole_detector.get_statistics()
        print(f"Potholes Detected: {stats['total_potholes']}")
    
    avg_rsri = rsri_calc.calculate_average_rsri()
    print(f"Average RSRI: {avg_rsri:.3f}")
    
    print("="*70)


def quick_info():
    """Display quick video info"""
    video_path = "road.mp4"
    
    if not Path(video_path).exists():
        print(f"✗ Video not found: {video_path}")
        return
    
    cap = cv2.VideoCapture(video_path)
    
    if cap.isOpened():
        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
        print(f"\n📹 Video Info: road.mp4")
        print(f"  Resolution: {width}x{height}")
        print(f"  FPS: {fps:.2f}")
        print(f"  Duration: {duration:.2f}s ({total_frames} frames)")
        
        cap.release()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--info":
        quick_info()
    else:
        test_video()
