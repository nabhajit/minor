# Road Safety Risk Index System - Usage Examples

## 🎯 Quick Usage Examples

### Example 1: Basic System Test

```powershell
# Start with webcam
python main.py
```

### Example 2: Process Video File

Edit `config/config.yaml`:
```yaml
video:
  source: "path/to/traffic_video.mp4"
```

Then run:
```powershell
python main.py
```

### Example 3: Custom RSRI Weights

If helmet violations are more critical in your area:

```yaml
risk_index:
  alpha: 0.50  # Helmet (increased)
  beta: 0.30   # Speed
  gamma: 0.20  # Pothole
```

---

## 🧪 Testing Scenarios

### Scenario 1: Test with Sample Images

```python
from cv_models.helmet_detection.helmet_detector import HelmetDetector
import cv2

detector = HelmetDetector('yolov8n.pt')
frame = cv2.imread('test_images/rider.jpg')
annotated, detections = detector.detect(frame)
cv2.imshow('Result', annotated)
cv2.waitKey(0)
```

### Scenario 2: Calculate RSRI Manually

```python
from utils.rsri_calculator import RoadSafetyRiskIndex

rsri = RoadSafetyRiskIndex()

# Example: Many helmet violations, moderate speed, few potholes
result = rsri.calculate(
    helmet_risk=0.8,
    speed_risk=0.5,
    pothole_risk=0.2
)

print(f"RSRI: {result['rsri']}")
print(f"Risk Level: {result['risk_level']}")
print(f"Recommendations: {result['recommendations']}")
```

### Scenario 3: Custom MQTT Topics

```python
from mqtt_system.mqtt_publisher import MQTTPublisher

publisher = MQTTPublisher('broker.hivemq.com', 1883, 'MyLocation')
publisher.connect()

# Send custom alert
publisher.publish_helmet_violation({
    'risk_level': 'Critical',
    'confidence': 0.98,
    'location_details': 'Sector 12, Junction A'
})
```

---

## 📊 Data Analysis Examples

### Example: Find Most Dangerous States

```python
import pandas as pd

df = pd.read_csv('datasets/road_accidents_india/Statewise_Accidents.csv')

# Top 5 states by accidents
top_states = df.groupby('State')['Total_Accidents'].sum().sort_values(ascending=False).head(5)
print(top_states)
```

### Example: Overspeed Contribution

```python
causes = pd.read_csv('datasets/road_accidents_india/Accident_Cause.csv')

overspeed_total = causes['Overspeeding'].sum()
total_accidents = causes['Total_Accidents'].sum()

percentage = (overspeed_total / total_accidents) * 100
print(f"Overspeeding accounts for {percentage:.2f}% of accidents")
```

---

## 🎬 Creating Demo Scenarios

### Scenario 1: Safe Road

```python
# Low risks across all parameters
result = rsri.calculate(
    helmet_risk=0.1,
    speed_risk=0.15,
    pothole_risk=0.1
)
# Expected: RSRI ~0.12, Level: Safe
```

### Scenario 2: Dangerous Intersection

```python
# High violations everywhere
result = rsri.calculate(
    helmet_risk=0.85,
    speed_risk=0.90,
    pothole_risk=0.70
)
# Expected: RSRI ~0.83, Level: High/Critical
```

### Scenario 3: Poor Road Conditions

```python
# Focus on infrastructure
result = rsri.calculate(
    helmet_risk=0.2,
    speed_risk=0.3,
    pothole_risk=0.95
)
# Expected: High pothole contribution
```

---

## 🖥️ Dashboard Usage

### Access Dashboard

1. Start dashboard:
   ```powershell
   streamlit run dashboard/streamlit_app.py
   ```

2. Open browser: http://localhost:8501

### Dashboard Features

**1. Real-Time Monitoring**
- RSRI gauge updates live
- Component scores
- Alert feed

**2. Filters**
- Show/hide alert types
- Time range selection

**3. Export**
- Download CSV
- Save JSON logs

**4. Configuration**
- Change location
- Adjust refresh rate

---

## 📈 Performance Monitoring

### Check System Performance

```python
import time
import cv2
from main import RoadSafetySystem

system = RoadSafetySystem()

cap = cv2.VideoCapture(0)
start_time = time.time()
frame_count = 0

for _ in range(100):  # Process 100 frames
    ret, frame = cap.read()
    if ret:
        processed, _ = system.process_frame(frame)
        frame_count += 1

elapsed = time.time() - start_time
fps = frame_count / elapsed
print(f"Average FPS: {fps:.2f}")
```

---

## 🔧 Customization Examples

### Example 1: Add Custom Alert Handler

```python
from mqtt_system.mqtt_subscriber import MQTTSubscriber

def my_alert_handler(alert):
    """Custom handler for critical alerts"""
    if alert['payload'].get('risk_level') == 'Critical':
        # Send email, SMS, etc.
        print(f"🚨 CRITICAL ALERT: {alert}")

subscriber = MQTTSubscriber('broker.hivemq.com', 1883)
subscriber.register_handler('rsri', my_alert_handler)
subscriber.connect()
```

### Example 2: Save Detections to Database

```python
import sqlite3

def save_to_db(detection):
    conn = sqlite3.connect('detections.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO violations (timestamp, type, risk_level)
        VALUES (?, ?, ?)
    ''', (detection['timestamp'], detection['type'], detection['risk']))
    
    conn.commit()
    conn.close()
```

### Example 3: Custom Risk Calculation

```python
class CustomRSRI(RoadSafetyRiskIndex):
    def calculate(self, helmet_risk, speed_risk, pothole_risk):
        # Add time-of-day weighting
        from datetime import datetime
        hour = datetime.now().hour
        
        if 18 <= hour <= 22:  # Evening rush hour
            speed_risk *= 1.2  # Increase speed importance
        
        return super().calculate(helmet_risk, speed_risk, pothole_risk)
```

---

## 🎓 Academic Use Cases

### Use Case 1: Traffic Study

Collect data for different times:
- Morning rush: 7-9 AM
- Afternoon: 12-2 PM
- Evening rush: 5-8 PM
- Night: 10 PM-6 AM

Compare RSRI values.

### Use Case 2: Location Comparison

Test at multiple locations:
- Highway
- City intersection
- School zone
- Residential area

Identify high-risk zones.

### Use Case 3: Intervention Study

1. Record baseline RSRI
2. Implement intervention (speed breaker, signage)
3. Measure RSRI after intervention
4. Calculate improvement percentage

---

## 📱 Integration Examples

### Example 1: WhatsApp Alerts (using Twilio)

```python
from twilio.rest import Client

def send_whatsapp_alert(message):
    client = Client(account_sid, auth_token)
    
    client.messages.create(
        from_='whatsapp:+14155238886',
        body=message,
        to='whatsapp:+919876543210'
    )
```

### Example 2: Email Alerts

```python
import smtplib
from email.mime.text import MIMEText

def send_email_alert(alert_data):
    msg = MIMEText(f"Critical violation: {alert_data}")
    msg['Subject'] = 'Road Safety Alert'
    msg['From'] = 'system@example.com'
    msg['To'] = 'admin@example.com'
    
    with smtplib.SMTP('smtp.gmail.com', 587) as server:
        server.starttls()
        server.login('user', 'pass')
        server.send_message(msg)
```

### Example 3: REST API

```python
from flask import Flask, jsonify
from main import RoadSafetySystem

app = Flask(__name__)
system = RoadSafetySystem()

@app.route('/api/rsri')
def get_rsri():
    latest_rsri = system.rsri_calc.risk_history[-1]
    return jsonify(latest_rsri)

@app.route('/api/alerts')
def get_alerts():
    return jsonify(system.mqtt_publisher.messages_sent)

if __name__ == '__main__':
    app.run(port=5000)
```

---

## 🎬 Video Processing Examples

### Example 1: Batch Process Videos

```python
import os
from main import RoadSafetySystem

system = RoadSafetySystem()
video_folder = 'videos/'

for video_file in os.listdir(video_folder):
    if video_file.endswith('.mp4'):
        print(f"Processing {video_file}...")
        system.run(os.path.join(video_folder, video_file))
```

### Example 2: Extract Statistics

```python
import cv2
from main import RoadSafetySystem

system = RoadSafetySystem()
cap = cv2.VideoCapture('traffic.mp4')

rsri_values = []

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    _, rsri_result = system.process_frame(frame)
    rsri_values.append(rsri_result['rsri'])

print(f"Average RSRI: {sum(rsri_values)/len(rsri_values):.3f}")
print(f"Max RSRI: {max(rsri_values):.3f}")
print(f"Min RSRI: {min(rsri_values):.3f}")
```

---

## 🔍 Debugging Examples

### Enable Debug Logging

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('debug.log'),
        logging.StreamHandler()
    ]
)
```

### Visualize Detection Results

```python
from cv_models.helmet_detection.helmet_detector import HelmetDetector
import cv2

detector = HelmetDetector('yolov8n.pt')
frame = cv2.imread('test.jpg')

annotated, detections = detector.detect(frame)

print("Detections:")
for i, det in enumerate(detections):
    print(f"{i+1}. Class: {det['class']}, Confidence: {det['confidence']:.2f}")

cv2.imshow('Result', annotated)
cv2.waitKey(0)
```

---

## 📊 Report Generation Example

```python
from datetime import datetime
import json

def generate_report(system):
    report = {
        'timestamp': datetime.now().isoformat(),
        'location': system.config['project']['location'],
        'statistics': {
            'helmet_violations': system.helmet_detector.violation_count,
            'speed_violations': system.speed_detector.overspeed_count,
            'potholes': system.pothole_detector.pothole_count,
        },
        'rsri': {
            'average': system.rsri_calc.calculate_average_rsri(),
            'trend': system.rsri_calc.get_trend(),
        }
    }
    
    with open('report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print("Report generated: report.json")
```

---

**For more examples, check the source code documentation!**
