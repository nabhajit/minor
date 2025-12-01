"""
STAGE 4: MQTT Publisher - Real-Time Alert System
Publishes road safety alerts to MQTT broker
"""

import paho.mqtt.client as mqtt
import json
import logging
from datetime import datetime
from typing import Dict, Any
import time


class MQTTPublisher:
    """MQTT Publisher for road safety alerts"""
    
    def __init__(self, broker: str, port: int = 1883, location: str = "NH16_Sector12"):
        """
        Initialize MQTT Publisher
        
        Args:
            broker: MQTT broker address
            port: MQTT broker port
            location: Project location identifier
        """
        self.broker = broker
        self.port = port
        self.location = location
        self.client = mqtt.Client(client_id=f"road_safety_publisher_{int(time.time())}")
        self.connected = False
        self.logger = logging.getLogger(__name__)
        
        # Setup callbacks
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_publish = self._on_publish
        
        # Message counters
        self.messages_sent = {
            'helmet': 0,
            'overspeed': 0,
            'pothole': 0,
            'rsri': 0
        }
        
    def connect(self):
        """Connect to MQTT broker"""
        try:
            self.client.connect(self.broker, self.port, keepalive=60)
            self.client.loop_start()
            self.logger.info(f"✓ Connecting to MQTT broker: {self.broker}:{self.port}")
            
            # Wait for connection
            timeout = 10
            start_time = time.time()
            while not self.connected and (time.time() - start_time) < timeout:
                time.sleep(0.1)
            
            if self.connected:
                self.logger.info("✓ MQTT Publisher connected successfully")
            else:
                self.logger.warning("⚠ MQTT connection timeout")
                
        except Exception as e:
            self.logger.error(f"✗ MQTT connection failed: {e}")
    
    def disconnect(self):
        """Disconnect from MQTT broker"""
        self.client.loop_stop()
        self.client.disconnect()
        self.logger.info("✓ MQTT Publisher disconnected")
    
    def _on_connect(self, client, userdata, flags, rc):
        """Callback for connection"""
        if rc == 0:
            self.connected = True
            self.logger.info(f"✓ MQTT Publisher connected with code: {rc}")
        else:
            self.connected = False
            self.logger.error(f"✗ MQTT Connection failed with code: {rc}")
    
    def _on_disconnect(self, client, userdata, rc):
        """Callback for disconnection"""
        self.connected = False
        if rc != 0:
            self.logger.warning(f"⚠ Unexpected MQTT disconnection: {rc}")
    
    def _on_publish(self, client, userdata, mid):
        """Callback for successful publish"""
        self.logger.debug(f"Message {mid} published successfully")
    
    def publish_helmet_violation(self, violation_data: Dict[str, Any], qos: int = 1):
        """
        Publish helmet violation alert
        
        Args:
            violation_data: Violation details
            qos: Quality of Service level (0, 1, or 2)
        """
        topic = f"road/safety/helmet/{self.location}"
        
        message = {
            'location': self.location,
            'violation': 'No Helmet',
            'risk_level': violation_data.get('risk_level', 'Medium'),
            'confidence': violation_data.get('confidence', 0.0),
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'details': violation_data
        }
        
        self._publish(topic, message, qos)
        self.messages_sent['helmet'] += 1
    
    def publish_overspeed_alert(self, speed_data: Dict[str, Any], qos: int = 1):
        """
        Publish overspeeding alert
        
        Args:
            speed_data: Speed violation details
            qos: Quality of Service level
        """
        topic = f"road/safety/overspeed/{self.location}"
        
        message = {
            'location': self.location,
            'violation': 'Overspeeding',
            'speed_kmh': speed_data.get('speed', 0),
            'speed_limit': speed_data.get('speed_limit', 60),
            'vehicle_type': speed_data.get('vehicle_type', 'unknown'),
            'track_id': speed_data.get('track_id', 0),
            'risk_level': 'High' if speed_data.get('speed', 0) > 80 else 'Medium',
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'details': speed_data
        }
        
        self._publish(topic, message, qos)
        self.messages_sent['overspeed'] += 1
    
    def publish_pothole_alert(self, pothole_data: Dict[str, Any], qos: int = 1):
        """
        Publish pothole detection alert
        
        Args:
            pothole_data: Pothole details
            qos: Quality of Service level
        """
        topic = f"road/maintenance/pothole/{self.location}"
        
        message = {
            'location': self.location,
            'issue': 'Pothole Detected',
            'severity': pothole_data.get('severity', 'medium'),
            'area_pixels': pothole_data.get('area', 0),
            'confidence': pothole_data.get('confidence', 0.0),
            'risk_level': self._pothole_risk_level(pothole_data.get('severity', 'medium')),
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'details': pothole_data
        }
        
        self._publish(topic, message, qos)
        self.messages_sent['pothole'] += 1
    
    def publish_rsri_update(self, rsri_data: Dict[str, Any], qos: int = 1):
        """
        Publish Road Safety Risk Index update
        
        Args:
            rsri_data: RSRI calculation results
            qos: Quality of Service level
        """
        topic = f"road/safety/rsri/{self.location}"
        
        message = {
            'location': self.location,
            'rsri_score': rsri_data.get('rsri', 0.0),
            'risk_level': rsri_data.get('risk_level', 'Low'),
            'dominant_risk': rsri_data.get('dominant_risk', 'UNKNOWN'),
            'components': rsri_data.get('components', {}),
            'recommendations': rsri_data.get('recommendations', []),
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self._publish(topic, message, qos)
        self.messages_sent['rsri'] += 1
    
    def _publish(self, topic: str, message: Dict[str, Any], qos: int):
        """
        Internal publish method
        
        Args:
            topic: MQTT topic
            message: Message dictionary
            qos: Quality of Service
        """
        if not self.connected:
            self.logger.warning("⚠ Not connected to MQTT broker")
            return
        
        try:
            message_json = json.dumps(message)
            result = self.client.publish(topic, message_json, qos=qos)
            
            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                self.logger.debug(f"✓ Published to {topic}")
            else:
                self.logger.error(f"✗ Publish failed: {result.rc}")
                
        except Exception as e:
            self.logger.error(f"✗ Publish error: {e}")
    
    def _pothole_risk_level(self, severity: str) -> str:
        """Map pothole severity to risk level"""
        mapping = {
            'small': 'Low',
            'medium': 'Medium',
            'large': 'High',
            'critical': 'Critical'
        }
        return mapping.get(severity, 'Medium')
    
    def get_statistics(self) -> Dict[str, int]:
        """Get message statistics"""
        return {
            'total_messages': sum(self.messages_sent.values()),
            **self.messages_sent
        }
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()


def test_mqtt_publisher():
    """Test MQTT publisher functionality"""
    print("="*70)
    print("TESTING MQTT PUBLISHER")
    print("="*70)
    
    # Configuration
    BROKER = "broker.hivemq.com"  # Free public broker
    PORT = 1883
    LOCATION = "NH16_Sector12"
    
    # Initialize publisher
    publisher = MQTTPublisher(BROKER, PORT, LOCATION)
    publisher.connect()
    
    if not publisher.connected:
        print("✗ Failed to connect to MQTT broker")
        return
    
    print("\n✓ Connected to MQTT broker")
    print(f"  Publishing to topics with location: {LOCATION}")
    print(f"  Use MQTT client to subscribe to: road/#")
    
    # Test helmet violation
    print("\n1. Publishing helmet violation alert...")
    publisher.publish_helmet_violation({
        'risk_level': 'High',
        'confidence': 0.95,
        'rider_count': 1
    })
    time.sleep(1)
    
    # Test overspeed alert
    print("2. Publishing overspeed alert...")
    publisher.publish_overspeed_alert({
        'speed': 85,
        'speed_limit': 60,
        'vehicle_type': 'car',
        'track_id': 42
    })
    time.sleep(1)
    
    # Test pothole alert
    print("3. Publishing pothole alert...")
    publisher.publish_pothole_alert({
        'severity': 'large',
        'area': 3500,
        'confidence': 0.88
    })
    time.sleep(1)
    
    # Test RSRI update
    print("4. Publishing RSRI update...")
    publisher.publish_rsri_update({
        'rsri': 0.75,
        'risk_level': 'High',
        'dominant_risk': 'SPEED',
        'components': {
            'helmet_risk': 0.6,
            'speed_risk': 0.9,
            'pothole_risk': 0.5
        },
        'recommendations': [
            'Deploy speed cameras',
            'Increase police presence'
        ]
    })
    time.sleep(1)
    
    # Statistics
    stats = publisher.get_statistics()
    print(f"\n✓ Test completed!")
    print(f"  Total messages sent: {stats['total_messages']}")
    print(f"  Breakdown: {stats}")
    
    # Disconnect
    publisher.disconnect()
    print("\n✓ Disconnected from MQTT broker")


if __name__ == "__main__":
    test_mqtt_publisher()
