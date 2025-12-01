"""
Test script to verify system components
"""

import sys
from pathlib import Path
import os

# Change to project root directory
PROJECT_ROOT = Path(__file__).parent.parent
os.chdir(PROJECT_ROOT)
sys.path.append(str(PROJECT_ROOT))

def test_imports():
    """Test if all required packages are installed"""
    print("="*70)
    print("TESTING IMPORTS")
    print("="*70)
    
    packages = [
        ('cv2', 'opencv-python'),
        ('ultralytics', 'ultralytics'),
        ('paho.mqtt.client', 'paho-mqtt'),
        ('streamlit', 'streamlit'),
        ('pandas', 'pandas'),
        ('numpy', 'numpy'),
        ('yaml', 'pyyaml'),
        ('plotly', 'plotly'),
    ]
    
    failed = []
    
    for module, package in packages:
        try:
            __import__(module)
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} - NOT INSTALLED")
            failed.append(package)
    
    if failed:
        print("\n❌ Some packages are missing!")
        print("Run: pip install " + " ".join(failed))
        return False
    else:
        print("\n✅ All packages installed successfully!")
        return True


def test_config():
    """Test if configuration file exists and is valid"""
    print("\n" + "="*70)
    print("TESTING CONFIGURATION")
    print("="*70)
    
    config_path = Path('config/config.yaml')
    
    if not config_path.exists():
        print(f"✗ Config file not found: {config_path}")
        return False
    
    try:
        import yaml
        with open(config_path) as f:
            config = yaml.safe_load(f)
        
        required_sections = ['project', 'helmet_detection', 'speed_detection', 
                            'pothole_detection', 'risk_index', 'mqtt']
        
        for section in required_sections:
            if section in config:
                print(f"✓ {section}")
            else:
                print(f"✗ {section} - MISSING")
                return False
        
        print("\n✅ Configuration file is valid!")
        return True
        
    except Exception as e:
        print(f"✗ Error reading config: {e}")
        return False


def test_directories():
    """Test if required directories exist"""
    print("\n" + "="*70)
    print("TESTING DIRECTORIES")
    print("="*70)
    
    dirs = [
        'config',
        'cv_models/helmet_detection',
        'cv_models/speed_detection',
        'cv_models/pothole_detection',
        'mqtt_system',
        'dashboard',
        'utils',
        'datasets',
        'outputs',
        'models',     # New: Model weights
        'data',       # New: Data files
        'scripts',    # New: Utility scripts
        'tests',      # New: Test files
        'notebooks',  # New: Jupyter notebooks
        'docs'        # New: Documentation
    ]
    
    all_exist = True
    
    for dir_path in dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"✓ {dir_path}")
        else:
            print(f"✗ {dir_path} - MISSING")
            all_exist = False
    
    if all_exist:
        print("\n✅ All directories exist!")
    else:
        print("\n⚠ Some directories are missing (they will be created when needed)")
    
    return True


def test_yolo_models():
    """Test if YOLO can be initialized"""
    print("\n" + "="*70)
    print("TESTING YOLO MODELS")
    print("="*70)
    
    try:
        from ultralytics import YOLO
        
        # Test detection model
        print("Loading YOLOv8n detection model...")
        model = YOLO('models/yolov8n.pt')
        print("✓ Detection model loaded")
        
        # Test segmentation model
        print("Loading YOLOv8n-seg segmentation model...")
        model_seg = YOLO('models/yolov8n-seg.pt')
        print("✓ Segmentation model loaded")
        
        print("\n✅ YOLO models working!")
        return True
        
    except Exception as e:
        print(f"✗ YOLO error: {e}")
        return False


def test_mqtt():
    """Test MQTT connection"""
    print("\n" + "="*70)
    print("TESTING MQTT CONNECTION")
    print("="*70)
    
    try:
        import paho.mqtt.client as mqtt
        import time
        
        connected = False
        
        def on_connect(client, userdata, flags, rc):
            nonlocal connected
            if rc == 0:
                connected = True
        
        client = mqtt.Client()
        client.on_connect = on_connect
        
        print("Connecting to broker.hivemq.com...")
        client.connect("broker.hivemq.com", 1883, 60)
        client.loop_start()
        
        # Wait for connection
        timeout = 5
        start = time.time()
        while not connected and (time.time() - start) < timeout:
            time.sleep(0.1)
        
        client.loop_stop()
        client.disconnect()
        
        if connected:
            print("✓ MQTT connection successful")
            print("\n✅ MQTT working!")
            return True
        else:
            print("✗ MQTT connection timeout")
            print("\n⚠ Check your internet connection")
            return False
            
    except Exception as e:
        print(f"✗ MQTT error: {e}")
        return False


def test_webcam():
    """Test if webcam is accessible"""
    print("\n" + "="*70)
    print("TESTING WEBCAM")
    print("="*70)
    
    try:
        import cv2
        
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("✗ Cannot open webcam")
            print("   Try using a video file instead")
            return False
        
        ret, frame = cap.read()
        cap.release()
        
        if ret:
            print("✓ Webcam accessible")
            print(f"  Frame size: {frame.shape[1]}x{frame.shape[0]}")
            print("\n✅ Webcam working!")
            return True
        else:
            print("✗ Cannot read from webcam")
            return False
            
    except Exception as e:
        print(f"✗ Webcam error: {e}")
        return False


def run_all_tests():
    """Run all tests"""
    print("""
╔══════════════════════════════════════════════════════════════════╗
║           ROAD SAFETY SYSTEM - COMPONENT TEST                    ║
╚══════════════════════════════════════════════════════════════════╝
    """)
    
    results = {
        'Imports': test_imports(),
        'Configuration': test_config(),
        'Directories': test_directories(),
        'YOLO Models': test_yolo_models(),
        'MQTT Connection': test_mqtt(),
        'Webcam': test_webcam()
    }
    
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    for test, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test:20} {status}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n🎉 All tests passed! System is ready to use.")
        print("\nNext steps:")
        print("1. Download datasets (if needed)")
        print("2. Run: python main.py")
        print("3. Open dashboard: streamlit run dashboard/streamlit_app.py")
    else:
        print("\n⚠ Some tests failed. Please fix issues before proceeding.")
    
    print("="*70)
    
    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
