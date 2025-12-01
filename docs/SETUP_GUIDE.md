# Road Safety Risk Index System - Setup & Deployment Guide

## 📋 Complete Setup Instructions

### Prerequisites

- Python 3.8 or higher
- Webcam or video files for testing
- Internet connection (for MQTT)
- 8GB+ RAM recommended
- GPU optional (for faster processing)

---

## 🔧 Installation Steps

### 1. Clone/Extract Project

```powershell
cd C:\Users\Nabhajit\Desktop\minor2
```

### 2. Create Virtual Environment

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Verify activation (you should see (venv) in prompt)
```

### 3. Install Dependencies

```powershell
# Upgrade pip first
python -m pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt

# This will install:
# - ultralytics (YOLOv8)
# - opencv-python
# - paho-mqtt
# - streamlit
# - pandas, numpy, plotly
# - and more...
```

**Note:** Installation may take 5-10 minutes depending on your internet speed.

### 4. Verify Installation

```powershell
# Test Python imports
python -c "import cv2, ultralytics, streamlit, paho.mqtt.client; print('✓ All imports successful!')"
```

---

## 📊 Stage 1: Data Analysis Setup

### Download Dataset

1. **Visit Kaggle:**
   - URL: https://www.kaggle.com/datasets/sumansharmadata/road-accidents-india-analysis-dataset
   
2. **Download Dataset:**
   - Click "Download" button
   - Extract ZIP file
   
3. **Place Files:**
   ```
   minor2/datasets/road_accidents_india/
   ├── Statewise_Accidents.csv
   ├── Accident_Cause.csv
   └── Vehicle_Type_Casualties.csv
   ```

### Run Analysis

```powershell
python data_analysis/analyze_accidents.py
```

**Expected Output:**
```
======================================================================
STAGE 1: ROAD ACCIDENT DATA ANALYSIS
======================================================================

Loading datasets...
✓ Loaded Statewise_Accidents.csv: (rows, columns)
✓ Loaded Accident_Cause.csv: (rows, columns)
✓ Loaded Vehicle_Type_Casualties.csv: (rows, columns)

=== Year-wise Accident Trends ===
...

✓ Insights saved to: outputs/data_analysis/insights.json
✓ Report saved to: outputs/data_analysis/analysis_report.txt
```

**Deliverables:**
- `outputs/data_analysis/insights.json`
- `outputs/data_analysis/analysis_report.txt`

---

## 🤖 Stage 2: Computer Vision Models

### Option A: Use Pretrained Models (Quick Start)

The system will automatically download pretrained YOLO models on first run:
- `yolov8n.pt` - For general detection
- `yolov8n-seg.pt` - For segmentation

```powershell
# Test helmet detection (will auto-download model)
python cv_models/helmet_detection/helmet_detector.py
```

### Option B: Train Custom Models (Recommended)

#### Helmet Detection Model

**1. Prepare Dataset:**

Download helmet dataset:
- https://www.kaggle.com/datasets/andrewmvd/helmet-detection
- https://universe.roboflow.com/helmet-detection-datasets

**Dataset Structure:**
```
datasets/helmet/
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
nc: 2
names: ['helmet', 'no_helmet']
```

**2. Train Model:**

```python
from ultralytics import YOLO

# Load pretrained model
model = YOLO('yolov8n.pt')

# Train
results = model.train(
    data='datasets/helmet/data.yaml',
    epochs=50,
    imgsz=640,
    batch=16,
    patience=10,
    project='cv_models/helmet_detection',
    name='train'
)
```

**3. Update Config:**

Edit `config/config.yaml`:
```yaml
helmet_detection:
  model_path: "cv_models/helmet_detection/train/weights/best.pt"
```

#### Pothole Detection Model

**1. Download Dataset:**
- https://www.kaggle.com/datasets/chitholian/annotated-potholes-dataset

**2. Train Segmentation Model:**

```python
from ultralytics import YOLO

model = YOLO('yolov8n-seg.pt')

results = model.train(
    data='datasets/pothole/data.yaml',
    epochs=50,
    imgsz=640,
    project='cv_models/pothole_detection',
    name='train'
)
```

---

## ⚙️ Stage 3: System Configuration

### Edit Configuration File

Open `config/config.yaml` and adjust:

```yaml
# Project location
project:
  location: "NH16_Sector12"  # Change to your location

# Speed settings
speed_detection:
  speed_threshold_kmh: 60  # Adjust speed limit
  pixel_to_meter_ratio: 0.05  # CALIBRATE THIS!
  
# RSRI weights
risk_index:
  alpha: 0.35  # Helmet weight
  beta: 0.40   # Speed weight
  gamma: 0.25  # Pothole weight

# Video source
video:
  source: 0  # 0 for webcam, or "path/to/video.mp4"
  save_processed: true
```

### Calibrate Speed Detection

**Important:** For accurate speed measurement:

1. **Setup Camera:**
   - Fixed position
   - Clear view of road
   - Note: Height and angle affect accuracy

2. **Measure Reference Distance:**
   - Mark 10 meters on the road
   - Measure in pixels in video
   - Calculate ratio: `10 / pixel_distance`

3. **Update Config:**
   ```yaml
   pixel_to_meter_ratio: 0.05  # Your calculated value
   ```

---

## 🧪 Stage 4: Testing Individual Modules

### Test 1: Helmet Detection

```powershell
python cv_models/helmet_detection/helmet_detector.py
```

**What to expect:**
- Window showing video feed
- Bounding boxes on riders
- Green = helmet, Red = no helmet
- Risk score displayed

**Press 'q' to quit**

### Test 2: Speed Detection

```powershell
python cv_models/speed_detection/speed_detector.py
```

**What to expect:**
- Vehicle tracking with IDs
- Speed displayed in km/h
- Red box = overspeeding
- Trajectory lines

### Test 3: Pothole Detection

```powershell
python cv_models/pothole_detection/pothole_detector.py
```

**What to expect:**
- Colored overlays on potholes
- Severity levels (small/medium/large)
- Area measurements

### Test 4: RSRI Calculator

```powershell
python utils/rsri_calculator.py
```

**What to expect:**
- Example scenarios
- RSRI calculations
- Recommendations

### Test 5: MQTT System

**Terminal 1 (Subscriber):**
```powershell
python mqtt_system/mqtt_subscriber.py
```

**Terminal 2 (Publisher):**
```powershell
python mqtt_system/mqtt_publisher.py
```

**What to expect:**
- Messages sent from publisher
- Received and displayed by subscriber
- JSON payloads with alert data

---

## 🚀 Stage 5: Run Complete System

### Start Main System

```powershell
python main.py
```

**System will:**
1. Initialize all detectors
2. Connect to MQTT broker
3. Start video processing
4. Display annotated video
5. Send real-time alerts

**Keyboard Controls:**
- `q` - Quit
- `s` - Save screenshot

### Launch Dashboard

**In a NEW terminal:**

```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Start dashboard
streamlit run dashboard/streamlit_app.py
```

**Dashboard will open at:** http://localhost:8501

**Features:**
- Live RSRI gauge
- Component breakdown
- Alert timeline
- Recent alerts table
- Export functionality

---

## 📸 Creating Demo Video

### Using OBS Studio (Free)

1. **Download OBS:** https://obsproject.com/
2. **Setup Scene:**
   - Add "Window Capture" for main.py window
   - Add "Browser Source" for dashboard
3. **Start Recording**
4. **Run system and interact**
5. **Stop and save video**

### Using PowerPoint Screen Recording

1. Insert > Screen Recording
2. Select area
3. Record system in action
4. Save video

---

## 📊 Creating Presentation

### Key Slides

1. **Title Slide**
   - Project name
   - Your details

2. **Problem Statement**
   - Road accident statistics from analysis
   - Need for proactive system

3. **Data Analysis Results**
   - Charts from analysis
   - Key insights

4. **System Architecture**
   ```
   Video Input → CV Models → RSRI → MQTT → Dashboard
   ```

5. **Technologies Used**
   - Table from README

6. **Implementation**
   - Code snippets
   - Flowcharts

7. **Results**
   - Screenshots
   - Detection accuracy
   - RSRI examples

8. **Demo**
   - Live demonstration
   - Or video

9. **Applications**
   - Smart cities
   - Traffic management
   - Accident prevention

10. **Future Scope**
    - Enhancements
    - Scalability

11. **Conclusion**
    - Summary
    - Impact

---

## 🎓 For Academic Report

### Chapter Structure

**Chapter 1: Introduction**
- Background
- Problem statement
- Objectives
- Scope
- Organization of report

**Chapter 2: Literature Survey**
- Existing systems
- Related work
- Research gap
- Proposed solution

**Chapter 3: Data Analysis**
- Dataset description
- Analysis methodology
- Results and insights
- Justification for AI system

**Chapter 4: System Design**
- System architecture
- Module design
- Flowcharts
- Database design (if any)

**Chapter 5: Implementation**
- Technologies used
- Module implementation
- Code snippets (key parts)
- Integration

**Chapter 6: Results and Discussion**
- Test cases
- Screenshots
- Performance metrics
- Comparison with existing systems

**Chapter 7: Conclusion and Future Scope**
- Summary
- Limitations
- Future enhancements
- Applications

**References**
- IEEE format
- At least 10-15 references

**Appendices**
- Code listings
- Dataset samples
- Configuration files

---

## 🐛 Common Issues & Solutions

### Issue: "ModuleNotFoundError: No module named 'ultralytics'"

**Solution:**
```powershell
.\venv\Scripts\Activate.ps1
pip install ultralytics
```

### Issue: "cv2.VideoCapture(0) not working"

**Solution:**
- Check webcam permissions
- Try different camera index: `cv2.VideoCapture(1)`
- Or use video file: `video_source="path/to/video.mp4"`

### Issue: "MQTT connection failed"

**Solution:**
- Check internet connection
- Try different broker: `broker.emqx.io`
- Check firewall settings

### Issue: "Slow FPS / System lag"

**Solution:**
- Use lighter model: `yolov8n.pt`
- Reduce image size in config: `imgsz=320`
- Close other applications
- Use GPU if available

### Issue: "Inaccurate speed detection"

**Solution:**
- Recalibrate `pixel_to_meter_ratio`
- Ensure camera is stable
- Check FPS setting matches actual video FPS

---

## 📦 Deployment Checklist

### Before Demo/Viva

- [ ] All dependencies installed
- [ ] Data analysis completed
- [ ] Models downloaded/trained
- [ ] Config file updated
- [ ] MQTT connection tested
- [ ] Dashboard tested
- [ ] Demo video prepared
- [ ] PPT ready
- [ ] Report printed

### Testing Checklist

- [ ] Helmet detection works
- [ ] Speed detection works
- [ ] Pothole detection works
- [ ] RSRI calculates correctly
- [ ] MQTT publishes alerts
- [ ] MQTT receives alerts
- [ ] Dashboard displays data
- [ ] System runs end-to-end

---

## 🌐 Alternative MQTT Brokers

If `broker.hivemq.com` is down:

1. **EMQX:** `broker.emqx.io:1883`
2. **Mosquitto:** `test.mosquitto.org:1883`
3. **Eclipse:** `mqtt.eclipseprojects.io:1883`

Update in `config/config.yaml`:
```yaml
mqtt:
  broker: "broker.emqx.io"
  port: 1883
```

---

## 💡 Tips for Viva

### Questions & Answers

**Q: Why this project?**
A: Data analysis shows X% accidents due to overspeeding, Y% due to no helmet, Z% due to road conditions. Our system addresses all three proactively.

**Q: Why YOLO?**
A: Real-time detection (30+ FPS), high accuracy (mAP 50+), easy to train, state-of-the-art.

**Q: How does RSRI help?**
A: Unified metric combining multiple risk factors, prioritizes locations needing intervention.

**Q: MQTT vs HTTP?**
A: MQTT is lightweight, pub-sub model, perfect for IoT, low bandwidth.

**Q: Real-world deployment?**
A: Traffic cameras → Edge devices (Jetson Nano) → MQTT → Cloud dashboard → Alerts to traffic police.

**Q: Accuracy?**
A: Depends on training data. With good dataset, YOLO achieves 90%+ accuracy.

**Q: Limitations?**
A: Weather conditions, night vision, occlusion, camera calibration required.

---

## 📞 Need Help?

1. **Check logs:** `outputs/logs/system.log`
2. **Review README:** Complete documentation
3. **Test individually:** Each module separately
4. **Check config:** Verify all paths and settings

---

**Good luck with your project! 🚀**
