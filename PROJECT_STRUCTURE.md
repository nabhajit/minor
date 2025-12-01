# 📁 PROJECT STRUCTURE

## AI-Powered Road Safety Risk Index System
### Organized Folder Structure

---

## 📂 Directory Overview

```
minor2/
│
├── 📄 main.py                      # Main application entry point
├── 📄 README.md                    # Project documentation
├── 📄 requirements.txt             # Python dependencies
├── 📄 .env.example                 # Environment variables template
├── 📄 .gitignore                   # Git ignore rules
│
├── 📁 config/                      # Configuration files
│   └── config.yaml                 # System configuration
│
├── 📁 cv_models/                   # Computer Vision Models
│   ├── helmet_detection/
│   │   ├── helmet_detector.py      # Helmet detection module
│   │   └── train_model.py          # Training script
│   ├── speed_detection/
│   │   ├── speed_detector.py       # Speed detection + tracking
│   │   └── yolov8n.pt              # Model weights
│   └── pothole_detection/
│       ├── pothole_detector.py     # Pothole detection module
│       └── train_model.py          # Training script
│
├── 📁 models/                      # Pre-trained Model Weights
│   ├── yolov8n.pt                  # YOLOv8 nano detection
│   └── yolov8n-seg.pt              # YOLOv8 nano segmentation
│
├── 📁 utils/                       # Utility Modules
│   ├── rsri_calculator.py          # RSRI calculation logic
│   └── helpers.py                  # Helper functions
│
├── 📁 mqtt_system/                 # MQTT Alert System
│   ├── mqtt_publisher.py           # Publish alerts
│   └── mqtt_subscriber.py          # Subscribe to alerts
│
├── 📁 dashboard/                   # Web Dashboard
│   └── streamlit_app.py            # Streamlit dashboard
│
├── 📁 data_analysis/               # Data Analysis Scripts
│   └── analyze_accidents.py        # Accident data analysis
│
├── 📁 scripts/                     # Utility Scripts
│   ├── evaluate_speed_detector.py  # Speed detector evaluation
│   ├── setup_helmet_dataset.py     # Helmet dataset setup
│   └── analyze_my_data.py          # Data analysis utilities
│
├── 📁 tests/                       # Test Scripts
│   ├── test_video.py               # Video processing tests
│   └── test_system.py              # System integration tests
│
├── 📁 notebooks/                   # Jupyter Notebooks
│   ├── train_speed_model.ipynb     # Speed model training
│   ├── train_helmet_model.ipynb    # Helmet model training
│   ├── train_pothole_model.ipynb   # Pothole model training
│   ├── evaluate_speed_model.ipynb  # Speed evaluation notebook
│   └── accident_analysis.ipynb     # Accident data analysis
│
├── 📁 data/                        # Data Files
│   ├── accident.csv                # Accident statistics
│   └── road.mp4                    # Sample road video
│
├── 📁 datasets/                    # Training Datasets
│   ├── README.md                   # Dataset instructions
│   ├── helmet_dataset/             # Helmet detection data
│   ├── pothole_dataset/            # Pothole detection data
│   └── speed_dataset/              # Speed detection data
│
├── 📁 outputs/                     # Generated Outputs
│   ├── README.md
│   ├── data_analysis/              # Analysis results
│   │   ├── analysis_report.txt
│   │   └── insights.json
│   ├── evaluation/                 # Model evaluation results
│   │   ├── speed_detector_metrics.json
│   │   ├── detection_matrix_full.png
│   │   ├── coco_metrics.png
│   │   ├── speed_analysis_full.png
│   │   ├── tracking_metrics.png
│   │   └── SPEED_DETECTOR_METRICS_SUMMARY.md
│   └── videos/                     # Processed videos
│
├── 📁 docs/                        # Documentation
│   ├── PROJECT_OVERVIEW.md         # Project overview
│   ├── SETUP_GUIDE.md              # Installation guide
│   ├── GETTING_STARTED.md          # Quick start guide
│   ├── QUICKSTART.md               # Quick reference
│   ├── USAGE_EXAMPLES.md           # Usage examples
│   ├── DEMO_NOTE.md                # Demo instructions
│   └── VIVA_PREPARATION.md         # Viva Q&A guide
│
└── 📁 .venv/                       # Virtual Environment
    └── (Python packages)

```

---

## 📋 Module Descriptions

### **Core Application**

| File | Purpose |
|------|---------|
| `main.py` | Main system entry point - runs complete RSRI system |
| `requirements.txt` | All Python dependencies |
| `config/config.yaml` | System configuration (thresholds, weights, MQTT) |

### **CV Models (`cv_models/`)**

#### Helmet Detection
- **`helmet_detector.py`**: YOLOv8-based helmet violation detection
- **`train_model.py`**: Script to train custom helmet model
- Classes: `helmet`, `no_helmet`, `rider`

#### Speed Detection
- **`speed_detector.py`**: Vehicle detection + ByteTrack tracking + speed estimation
- **`yolov8n.pt`**: Pre-trained COCO weights
- Detects: cars, motorcycles, buses, trucks, bicycles

#### Pothole Detection
- **`pothole_detector.py`**: YOLOv8-seg segmentation for road damage
- **`train_model.py`**: Training script for pothole segmentation
- Calculates severity based on area

### **Utilities (`utils/`)**

| File | Purpose |
|------|---------|
| `rsri_calculator.py` | RSRI = α(Helmet) + β(Speed) + γ(Pothole) |
| `helpers.py` | Configuration loading, logging, timestamps |

### **MQTT System (`mqtt_system/`)**

| File | Purpose |
|------|---------|
| `mqtt_publisher.py` | Publishes violation alerts to MQTT broker |
| `mqtt_subscriber.py` | Subscribes to alerts for monitoring |

**Topics:**
- `road_safety/helmet_violation`
- `road_safety/overspeed_alert`
- `road_safety/pothole_alert`
- `road_safety/rsri_update`

### **Dashboard (`dashboard/`)**

- **`streamlit_app.py`**: Web-based monitoring dashboard
  - Real-time RSRI visualization
  - Violation statistics
  - Alert history
  - Trend analysis

### **Data Analysis (`data_analysis/`)**

- **`analyze_accidents.py`**: Accident data analysis
- Generates insights from accident statistics

### **Scripts (`scripts/`)**

| Script | Purpose |
|--------|---------|
| `evaluate_speed_detector.py` | Comprehensive speed detector evaluation |
| `setup_helmet_dataset.py` | Download/prepare helmet training data |
| `analyze_my_data.py` | Custom data analysis utilities |

### **Tests (`tests/`)**

| Test | Purpose |
|------|---------|
| `test_video.py` | Test system on video file |
| `test_system.py` | Integration tests for complete system |

### **Notebooks (`notebooks/`)**

| Notebook | Purpose |
|----------|---------|
| `train_speed_model.ipynb` | Speed model training workflow |
| `train_helmet_model.ipynb` | Helmet model training workflow |
| `train_pothole_model.ipynb` | Pothole model training workflow |
| `evaluate_speed_model.ipynb` | Speed detector metrics + visualizations |
| `accident_analysis.ipynb` | Accident data exploration |

### **Data (`data/`)**

| File | Purpose |
|------|---------|
| `accident.csv` | Historical accident statistics |
| `road.mp4` | Sample road video for testing |

### **Models (`models/`)**

| File | Purpose |
|------|---------|
| `yolov8n.pt` | YOLOv8 nano detection weights (COCO) |
| `yolov8n-seg.pt` | YOLOv8 nano segmentation weights |

### **Outputs (`outputs/`)**

Generated results from system operation:
- **`data_analysis/`**: Analysis reports, insights
- **`evaluation/`**: Model metrics, confusion matrices, plots
- **`videos/`**: Processed videos with annotations

### **Documentation (`docs/`)**

| Document | Purpose |
|----------|---------|
| `PROJECT_OVERVIEW.md` | High-level project description |
| `SETUP_GUIDE.md` | Detailed installation instructions |
| `GETTING_STARTED.md` | Quick start guide |
| `USAGE_EXAMPLES.md` | Code examples and use cases |
| `VIVA_PREPARATION.md` | Comprehensive Q&A for viva |
| `DEMO_NOTE.md` | Demo presentation notes |

---

## 🚀 Quick Navigation

### **To Run the System:**
```bash
python main.py
```

### **To Test on Video:**
```bash
python tests/test_video.py
```

### **To Evaluate Speed Detector:**
```bash
python scripts/evaluate_speed_detector.py
```

### **To Launch Dashboard:**
```bash
streamlit run dashboard/streamlit_app.py
```

### **To Train Models:**
- Open notebooks in `notebooks/` folder
- Run `train_*_model.ipynb` notebooks

---

## 📊 Data Flow

```
Video Input (data/road.mp4)
    ↓
Main System (main.py)
    ↓
┌───────────────┼───────────────┐
│               │               │
▼               ▼               ▼
Helmet      Speed         Pothole
Detection   Detection     Detection
    ↓           ↓              ↓
Helmet Risk Speed Risk   Pothole Risk
    └───────────┼───────────────┘
                ↓
        RSRI Calculator
        (utils/rsri_calculator.py)
                ↓
        ┌───────┼───────┐
        ▼       ▼       ▼
    MQTT    Dashboard  Output
    Alerts  Display    Files
```

---

## 🔧 Configuration Files

### `config/config.yaml`
```yaml
helmet_detection:
  model_path: cv_models/helmet_detection/weights/best.pt
  confidence_threshold: 0.5

speed_detection:
  model_path: models/yolov8n.pt
  speed_threshold_kmh: 60
  pixel_to_meter_ratio: 0.05
  fps: 30

pothole_detection:
  model_path: cv_models/pothole_detection/weights/best.pt
  confidence_threshold: 0.5

risk_index:
  alpha: 0.35  # Helmet weight
  beta: 0.40   # Speed weight
  gamma: 0.25  # Pothole weight

mqtt:
  broker: mqtt.eclipseprojects.io
  port: 1883
  topic_prefix: road_safety
```

---

## 📦 Dependencies

See `requirements.txt` for complete list. Key dependencies:
- **ultralytics** (YOLOv8)
- **opencv-python** (Video processing)
- **torch** (Deep learning)
- **paho-mqtt** (MQTT messaging)
- **streamlit** (Dashboard)
- **matplotlib, seaborn** (Visualization)
- **scikit-learn** (Metrics)
- **numpy, pandas** (Data processing)

---

## 🎯 Key Features by Folder

| Folder | Key Features |
|--------|--------------|
| **cv_models/** | Detection algorithms, model training |
| **utils/** | RSRI calculation, helper functions |
| **mqtt_system/** | Real-time alerts, pub-sub messaging |
| **dashboard/** | Web UI, visualization |
| **scripts/** | Evaluation, data setup |
| **tests/** | System validation |
| **notebooks/** | Interactive development, training |
| **docs/** | Complete documentation |
| **data/** | Sample data for testing |
| **outputs/** | Generated results |

---

## 💡 Best Practices

1. **Always activate virtual environment** before running:
   ```bash
   .venv\Scripts\activate  # Windows
   ```

2. **Use config.yaml** for system parameters (don't hardcode)

3. **Keep models in `models/` folder** for easy access

4. **Store processed outputs** in `outputs/` folder

5. **Use notebooks/** for experimentation and training

6. **Run tests/** before deploying changes

7. **Update docs/** when adding features

8. **Check outputs/evaluation/** for model metrics

---

## 📝 Development Workflow

1. **Setup**: Install dependencies from `requirements.txt`
2. **Configure**: Edit `config/config.yaml`
3. **Train**: Use notebooks in `notebooks/`
4. **Test**: Run scripts in `tests/`
5. **Evaluate**: Use `scripts/evaluate_speed_detector.py`
6. **Deploy**: Run `main.py`
7. **Monitor**: Launch `dashboard/streamlit_app.py`

---

## 🎓 For Viva Preparation

See **`docs/VIVA_PREPARATION.md`** for:
- 26 comprehensive Q&A
- Model architecture explanations
- Performance metrics
- System design details
- Technical challenges
- Future improvements

---

## 📞 Support

- **Documentation**: Check `docs/` folder
- **Examples**: See `docs/USAGE_EXAMPLES.md`
- **Setup Issues**: Refer to `docs/SETUP_GUIDE.md`
- **Quick Start**: Read `docs/GETTING_STARTED.md`

---

**Last Updated**: November 12, 2025  
**Project**: AI-Powered Road Safety Risk Index System  
**Organization**: Clean, modular, production-ready structure
