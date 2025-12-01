# AI-Powered Road Safety Risk Index System

> 🎉 **Project Recently Organized!** All files moved to logical folders for better maintainability.  
> 📖 See `PROJECT_STRUCTURE.md` for complete folder details.

## 🎯 Project Overview

**Complete IoT + AI System for Proactive Road Safety Management**

This project combines Computer Vision, Deep Learning, and IoT to create a comprehensive Road Safety Risk Index (RSRI) that monitors:
- ✅ Helmet Violations (YOLOv8)
- ✅ Vehicle Overspeeding (YOLO + ByteTrack)
- ✅ Pothole Detection & Severity (YOLOv8-seg)
- ✅ Real-Time MQTT Alerts
- ✅ Interactive Dashboard

---

## 📁 Project Structure

**🎉 NEW: Organized folder structure for better maintainability!**

```
minor2/
├── 📄 main.py                      # Main application entry point
├── 📄 README.md                    # Project documentation
├── 📄 requirements.txt             # Python dependencies
├── 📄 PROJECT_STRUCTURE.md         # Detailed structure guide
│
├── 📁 config/                      # Configuration files
│   └── config.yaml                 # System configuration
│
├── 📁 cv_models/                   # Computer Vision Models
│   ├── helmet_detection/
│   ├── speed_detection/
│   └── pothole_detection/
│
├── 📁 models/                      # ⭐ Pre-trained weights
│   ├── yolov8n.pt
│   └── yolov8n-seg.pt
│
├── 📁 utils/                       # Utility modules
│   ├── rsri_calculator.py
│   └── helpers.py
│
├── 📁 mqtt_system/                 # MQTT alert system
│   ├── mqtt_publisher.py
│   └── mqtt_subscriber.py
│
├── 📁 dashboard/                   # Web dashboard
│   └── streamlit_app.py
│
├── 📁 data_analysis/               # Data analysis
│   └── analyze_accidents.py
│
├── 📁 scripts/                     # ⭐ Utility scripts
│   ├── evaluate_speed_detector.py
│   ├── setup_helmet_dataset.py
│   └── analyze_my_data.py
│
├── 📁 tests/                       # ⭐ Test scripts
│   ├── test_video.py
│   └── test_system.py
│
├── 📁 notebooks/                   # ⭐ Jupyter notebooks
│   ├── train_speed_model.ipynb
│   ├── train_helmet_model.ipynb
│   ├── train_pothole_model.ipynb
│   ├── evaluate_speed_model.ipynb
│   └── accident_analysis.ipynb
│
├── 📁 data/                        # ⭐ Data files
│   ├── accident.csv
│   └── road.mp4
│
├── 📁 datasets/                    # Training datasets
├── 📁 outputs/                     # Generated outputs
└── 📁 docs/                        # ⭐ Documentation
    ├── PROJECT_OVERVIEW.md
    ├── SETUP_GUIDE.md
    ├── VIVA_PREPARATION.md
    └── ... (all documentation)
```

**⭐ New Organized Folders:**
- **`models/`** - All pre-trained weights in one place
- **`scripts/`** - Utility scripts (evaluation, setup, analysis)
- **`tests/`** - All test files together
- **`notebooks/`** - All Jupyter notebooks in one location
- **`data/`** - Sample data files
- **`docs/`** - All documentation (MD files)

📖 **See `PROJECT_STRUCTURE.md` for detailed folder descriptions**

---

## 🚀 Quick Start Guide

### Step 1: Setup Environment

```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Download Dataset (for Data Analysis)

1. Visit: https://www.kaggle.com/datasets/sumansharmadata/road-accidents-india-analysis-dataset
2. Download and extract to `datasets/road_accidents_india/`

### Step 3: Configure System

```powershell
# Copy environment template
Copy-Item .env.example .env

# Edit config/config.yaml with your settings
```

### Step 4: Run Data Analysis (Stage 1)

```powershell
python data_analysis/analyze_accidents.py
```

**Output:** Analysis report in `outputs/data_analysis/`

### Step 5: Test Individual Modules

```powershell
# Test helmet detector
python cv_models/helmet_detection/helmet_detector.py

# Test speed detector
python cv_models/speed_detection/speed_detector.py

# Test pothole detector
python cv_models/pothole_detection/pothole_detector.py

# Test RSRI calculator
python utils/rsri_calculator.py

# Test MQTT publisher
python mqtt_system/mqtt_publisher.py

# Test MQTT subscriber (in another terminal)
python mqtt_system/mqtt_subscriber.py

# ⭐ NEW: Run complete system tests
python tests/test_video.py      # Test with video file
python tests/test_system.py     # Test entire pipeline
```

### Step 6: Run Complete System

```powershell
# Start the integrated system
python main.py
```

### Step 7: Launch Dashboard

```powershell
# In a new terminal
streamlit run dashboard/streamlit_app.py
```

Dashboard will open at: http://localhost:8501

---

## 📊 Stage-by-Stage Implementation

### Stage 1: Data Analysis ✅

**Purpose:** Justify the AI system with accident statistics

**Files:**
- `data_analysis/analyze_accidents.py`

**Steps:**
1. Download Kaggle dataset
2. Run analysis script
3. Review insights in `outputs/data_analysis/`

**Deliverables:**
- ✅ JSON insights
- ✅ Text report
- ✅ Data justification for project

---

### Stage 2: Computer Vision Models ✅

#### A. Helmet Detection

**Model:** YOLOv8 fine-tuned for helmet/no-helmet/rider

**Files:**
- `cv_models/helmet_detection/helmet_detector.py`

**Training:**
```python
from cv_models.helmet_detection.helmet_detector import train_helmet_model

# Prepare dataset in YOLO format
train_helmet_model(data_yaml='path/to/data.yaml', epochs=50)
```

**Testing:**
```powershell
python cv_models/helmet_detection/helmet_detector.py
```

#### B. Speed Detection

**Model:** YOLOv8 + ByteTrack for vehicle tracking

**Files:**
- `cv_models/speed_detection/speed_detector.py`

**Calibration:**
Edit in `config/config.yaml`:
```yaml
speed_detection:
  pixel_to_meter_ratio: 0.05  # Calibrate this!
  speed_threshold_kmh: 60
```

**Testing:**
```powershell
python cv_models/speed_detection/speed_detector.py
```

#### C. Pothole Detection

**Model:** YOLOv8-seg for segmentation

**Files:**
- `cv_models/pothole_detection/pothole_detector.py`

**Training:**
```python
from cv_models.pothole_detection.pothole_detector import train_pothole_model

train_pothole_model(data_yaml='path/to/data.yaml', epochs=50)
```

**Testing:**
```powershell
python cv_models/pothole_detection/pothole_detector.py
```

---

### Stage 3: Risk Index (RSRI) ✅

**Formula:**
```
RSRI = α(Helmet Risk) + β(Speed Risk) + γ(Pothole Risk)
```

**Default Weights:**
- α = 0.35 (Helmet)
- β = 0.40 (Speed)
- γ = 0.25 (Pothole)

**Files:**
- `utils/rsri_calculator.py`

**Usage:**
```python
from utils.rsri_calculator import RoadSafetyRiskIndex

rsri = RoadSafetyRiskIndex(alpha=0.35, beta=0.40, gamma=0.25)
result = rsri.calculate(helmet_risk=0.8, speed_risk=0.9, pothole_risk=0.3)
```

---

### Stage 4: MQTT Alerts ✅

**Protocol:** MQTT (IoT messaging)

**Files:**
- `mqtt_system/mqtt_publisher.py`
- `mqtt_system/mqtt_subscriber.py`

**Topics:**
- `road/safety/helmet/{location}`
- `road/safety/overspeed/{location}`
- `road/maintenance/pothole/{location}`
- `road/safety/rsri/{location}`

**Testing:**

Terminal 1 (Subscriber):
```powershell
python mqtt_system/mqtt_subscriber.py
```

Terminal 2 (Publisher):
```powershell
python mqtt_system/mqtt_publisher.py
```

**Free MQTT Broker:**
- Default: `broker.hivemq.com:1883`
- For production: Use private broker

---

### Stage 5: Dashboard ✅

**Technology:** Streamlit

**Files:**
- `dashboard/streamlit_app.py`

**Features:**
- 📊 Real-time RSRI gauge
- 📈 Component risk breakdown
- ⏱️ Alert timeline
- 📋 Live alert log
- 💾 Export functionality

**Running:**
```powershell
streamlit run dashboard/streamlit_app.py
```

---

## 🎓 Model Training Guide

### Dataset Format (YOLO)

```
dataset/
├── data.yaml
├── train/
│   ├── images/
│   └── labels/
└── val/
    ├── images/
    └── labels/
```

**data.yaml:**
```yaml
train: ./train/images
val: ./val/images
nc: 3  # number of classes
names: ['helmet', 'no_helmet', 'rider']
```

### Training Helmet Model

```python
from ultralytics import YOLO

model = YOLO('yolov8n.pt')
model.train(
    data='datasets/helmet/data.yaml',
    epochs=50,
    imgsz=640,
    project='cv_models/helmet_detection',
    name='train'
)
```

### Training Pothole Model (Segmentation)

```python
from ultralytics import YOLO

model = YOLO('yolov8n-seg.pt')
model.train(
    data='datasets/pothole/data.yaml',
    epochs=50,
    imgsz=640,
    project='cv_models/pothole_detection',
    name='train'
)
```

---

## ⚙️ Configuration

Edit `config/config.yaml`:

```yaml
# RSRI Weights
risk_index:
  alpha: 0.35  # Helmet
  beta: 0.40   # Speed
  gamma: 0.25  # Pothole

# Speed Settings
speed_detection:
  speed_threshold_kmh: 60
  pixel_to_meter_ratio: 0.05  # CALIBRATE THIS

# MQTT Broker
mqtt:
  broker: "broker.hivemq.com"
  port: 1883

# Video Source
video:
  source: 0  # 0 = webcam, or "path/to/video.mp4"
  save_processed: true
```

---

## 📸 Camera Calibration

To get accurate speed measurements:

1. Place camera at fixed position
2. Measure a known distance in the frame (e.g., 10 meters)
3. Measure the pixel distance in the video
4. Calculate ratio:
   ```
   pixel_to_meter_ratio = real_distance / pixel_distance
   ```
5. Update in `config.yaml`

---

## 🧪 Testing Checklist

- [ ] Data analysis runs successfully
- [ ] Helmet detector detects riders
- [ ] Speed detector tracks vehicles
- [ ] Pothole detector finds road damage
- [ ] RSRI calculator produces scores
- [ ] MQTT publisher sends messages
- [ ] MQTT subscriber receives messages
- [ ] Dashboard displays data
- [ ] Main system integrates all modules

---

## 📦 Deliverables Checklist

### For Viva/Presentation

- [x] **Code:** Complete Python implementation
- [x] **Data Analysis:** Accident insights + justification
- [x] **CV Models:** 3 detection modules
- [x] **RSRI Module:** Risk calculation
- [x] **MQTT System:** Real-time alerts
- [x] **Dashboard:** Interactive visualization
- [ ] **Documentation:** This README
- [ ] **Demo Video:** System in action
- [ ] **PPT:** Project presentation

### For Report

- [ ] Introduction + Problem Statement
- [ ] Literature Survey
- [ ] Data Analysis Results
- [ ] System Architecture Diagram
- [ ] Algorithm Flowcharts
- [ ] Implementation Details
- [ ] Results & Screenshots
- [ ] Future Scope
- [ ] References

---

## 🎯 Tech Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Language | Python 3.10+ | Core implementation |
| Deep Learning | PyTorch | Model backend |
| Computer Vision | Ultralytics YOLOv8 | Detection & segmentation |
| Object Tracking | ByteTrack | Vehicle tracking |
| IoT Messaging | MQTT (paho-mqtt) | Real-time alerts |
| Dashboard | Streamlit | Web interface |
| Visualization | Plotly, Matplotlib | Charts & graphs |
| Data Analysis | Pandas, NumPy | Data processing |

---

## 🐛 Troubleshooting

### Issue: Model not found
**Solution:** Download pretrained YOLO models or train custom models

### Issue: MQTT connection failed
**Solution:** Check broker address and internet connection

### Issue: Webcam not opening
**Solution:** Change `video_source` to video file path

### Issue: Slow FPS
**Solution:** 
- Use smaller YOLO model (yolov8n)
- Reduce image size in config
- Use GPU if available

### Issue: Inaccurate speed detection
**Solution:** Calibrate `pixel_to_meter_ratio` properly

---

## 🚀 Deployment Options

### Local Deployment
- Run on laptop/desktop with webcam
- Use for demos and development

### Edge Deployment
- **Jetson Nano:** For on-site deployment
- **Raspberry Pi 4:** Budget-friendly option
- Use lighter models (YOLOv8n)

### Cloud Deployment
- Upload video to cloud
- Process and send alerts
- Use for traffic camera feeds

---

## 📚 Dataset Sources

1. **Helmet Detection:**
   - https://www.kaggle.com/datasets/andrewmvd/helmet-detection

2. **Pothole Detection:**
   - https://www.kaggle.com/datasets/chitholian/annotated-potholes-dataset

3. **Road Accidents (Analysis):**
   - https://www.kaggle.com/datasets/sumansharmadata/road-accidents-india-analysis-dataset

---

## 🎓 For Viva Questions

**Q: Why use YOLOv8?**
A: Real-time performance, high accuracy, easy to train

**Q: How does RSRI work?**
A: Weighted combination of three risk factors with configurable weights

**Q: Why MQTT?**
A: Lightweight IoT protocol, perfect for real-time alerts

**Q: How to improve accuracy?**
A: More training data, better calibration, ensemble models

**Q: Real-world applications?**
A: Traffic management, smart cities, accident prevention

---

## 📞 Support

For issues or questions:
1. Check logs in `outputs/logs/system.log`
2. Review configuration in `config/config.yaml`
3. Test individual modules first
4. Check MQTT broker connectivity

---

## 📄 License

This is an educational project for academic purposes.

---

## 🌟 Future Enhancements

- [ ] Multi-camera support
- [ ] Deep learning for depth estimation
- [ ] Weather condition detection
- [ ] License plate recognition
- [ ] Automatic report generation
- [ ] Mobile app integration
- [ ] Database storage
- [ ] Advanced analytics

---

## ✅ Quick Commands Reference

```powershell
# Setup
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Testing
python tests/test_video.py              # Test with video
python tests/test_system.py             # Test full pipeline

# Scripts
python scripts/evaluate_speed_detector.py    # Evaluate model
python scripts/setup_helmet_dataset.py       # Setup datasets
python scripts/analyze_my_data.py            # Analyze data

# Main Applications
python main.py                          # Run complete system
streamlit run dashboard/streamlit_app.py # Launch dashboard

# Documentation
cat docs/VIVA_PREPARATION.md            # Viva Q&A guide
cat docs/SETUP_GUIDE.md                 # Setup instructions
cat PROJECT_STRUCTURE.md                # Folder structure
```

# Data Analysis
python data_analysis/analyze_accidents.py

# Test Modules
python cv_models/helmet_detection/helmet_detector.py
python cv_models/speed_detection/speed_detector.py
python cv_models/pothole_detection/pothole_detector.py
python utils/rsri_calculator.py

# MQTT Testing
python mqtt_system/mqtt_publisher.py    # Terminal 1
python mqtt_system/mqtt_subscriber.py   # Terminal 2

# Run System
python main.py

# Dashboard
streamlit run dashboard/streamlit_app.py
```

---

**Made with ❤️ for Road Safety**

**Project By:** [Your Name]  
**Date:** November 2025  
**Purpose:** Minor Project / Final Year Project
