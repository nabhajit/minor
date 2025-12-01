"""
STAGE 4: MQTT Subscriber - Receive and Log Alerts
Subscribes to road safety alerts and logs them
"""

import paho.mqtt.client as mqtt
import json
import logging
from datetime import datetime
from typing import Callable, Dict, Any, List
import time
from pathlib import Path


class MQTTSubscriber:
    """MQTT Subscriber for road safety alerts"""
    
    def __init__(self, broker: str, port: int = 1883, location: str = "NH16_Sector12"):
        """
        Initialize MQTT Subscriber
        
        Args:
            broker: MQTT broker address
            port: MQTT broker port
            location: Project location identifier
        """
        self.broker = broker
        self.port = port
        self.location = location
        self.client = mqtt.Client(client_id=f"road_safety_subscriber_{int(time.time())}")
        self.connected = False
        self.logger = logging.getLogger(__name__)
        
        # Setup callbacks
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
        
        # Alert storage
        self.alerts = []
        self.max_alerts = 1000
        
        # Custom handlers
        self.message_handlers = {}
        
        # Statistics
        self.messages_received = {
            'helmet': 0,
            'overspeed': 0,
            'pothole': 0,
            'rsri': 0,
            'total': 0
        }
        
    def connect(self):
        """Connect to MQTT broker and subscribe to topics"""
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
                self.logger.info("✓ MQTT Subscriber connected successfully")
            else:
                self.logger.warning("⚠ MQTT connection timeout")
                
        except Exception as e:
            self.logger.error(f"✗ MQTT connection failed: {e}")
    
    def disconnect(self):
        """Disconnect from MQTT broker"""
        self.client.loop_stop()
        self.client.disconnect()
        self.logger.info("✓ MQTT Subscriber disconnected")
    
    def _on_connect(self, client, userdata, flags, rc):
        """Callback for connection"""
        if rc == 0:
            self.connected = True
            self.logger.info(f"✓ MQTT Subscriber connected with code: {rc}")
            
            # Subscribe to all road safety topics
            topics = [
                (f"road/safety/helmet/{self.location}", 1),
                (f"road/safety/overspeed/{self.location}", 1),
                (f"road/maintenance/pothole/{self.location}", 1),
                (f"road/safety/rsri/{self.location}", 1),
                # Wildcard subscription for all locations
                ("road/#", 0)
            ]
            
            for topic, qos in topics:
                client.subscribe(topic, qos)
                self.logger.info(f"✓ Subscribed to: {topic}")
        else:
            self.connected = False
            self.logger.error(f"✗ MQTT Connection failed with code: {rc}")
    
    def _on_disconnect(self, client, userdata, rc):
        """Callback for disconnection"""
        self.connected = False
        if rc != 0:
            self.logger.warning(f"⚠ Unexpected MQTT disconnection: {rc}")
    
    def _on_message(self, client, userdata, msg):
        """Callback for received messages"""
        try:
            # Parse message
            payload = json.loads(msg.payload.decode())
            
            # Add metadata
            alert = {
                'topic': msg.topic,
                'payload': payload,
                'received_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'qos': msg.qos
            }
            
            # Store alert
            self.alerts.append(alert)
            if len(self.alerts) > self.max_alerts:
                self.alerts.pop(0)
            
            # Update statistics
            self.messages_received['total'] += 1
            if 'helmet' in msg.topic:
                self.messages_received['helmet'] += 1
            elif 'overspeed' in msg.topic:
                self.messages_received['overspeed'] += 1
            elif 'pothole' in msg.topic:
                self.messages_received['pothole'] += 1
            elif 'rsri' in msg.topic:
                self.messages_received['rsri'] += 1
            
            # Log alert
            self._log_alert(alert)
            
            # Call custom handlers
            for pattern, handler in self.message_handlers.items():
                if pattern in msg.topic:
                    handler(alert)
                    
        except Exception as e:
            self.logger.error(f"✗ Error processing message: {e}")
    
    def _log_alert(self, alert: Dict[str, Any]):
        """Log alert to console"""
        topic = alert['topic']
        payload = alert['payload']
        
        log_msg = f"\n{'='*60}\n"
        log_msg += f"📢 ALERT RECEIVED: {topic}\n"
        log_msg += f"Time: {alert['received_at']}\n"
        
        if 'helmet' in topic:
            log_msg += f"⚠ Helmet Violation Detected\n"
            log_msg += f"  Risk Level: {payload.get('risk_level', 'Unknown')}\n"
        elif 'overspeed' in topic:
            log_msg += f"⚠ Overspeeding Detected\n"
            log_msg += f"  Speed: {payload.get('speed_kmh', 0)} km/h\n"
            log_msg += f"  Limit: {payload.get('speed_limit', 0)} km/h\n"
        elif 'pothole' in topic:
            log_msg += f"⚠ Pothole Detected\n"
            log_msg += f"  Severity: {payload.get('severity', 'Unknown')}\n"
        elif 'rsri' in topic:
            log_msg += f"📊 RSRI Update\n"
            log_msg += f"  Score: {payload.get('rsri_score', 0)}\n"
            log_msg += f"  Risk Level: {payload.get('risk_level', 'Unknown')}\n"
        
        log_msg += f"{'='*60}\n"
        
        print(log_msg)
    
    def register_handler(self, topic_pattern: str, handler: Callable):
        """
        Register custom message handler
        
        Args:
            topic_pattern: Topic pattern to match
            handler: Callback function(alert_dict)
        """
        self.message_handlers[topic_pattern] = handler
        self.logger.info(f"✓ Registered handler for: {topic_pattern}")
    
    def get_alerts(self, filter_topic: str = None, limit: int = None) -> List[Dict]:
        """
        Get received alerts
        
        Args:
            filter_topic: Filter by topic pattern (optional)
            limit: Maximum number of alerts to return
            
        Returns:
            List of alerts
        """
        alerts = self.alerts
        
        if filter_topic:
            alerts = [a for a in alerts if filter_topic in a['topic']]
        
        if limit:
            alerts = alerts[-limit:]
        
        return alerts
    
    def get_statistics(self) -> Dict[str, int]:
        """Get message statistics"""
        return self.messages_received.copy()
    
    def save_alerts_to_file(self, output_path: str = "outputs/alerts/alerts_log.json"):
        """Save alerts to JSON file"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(self.alerts, f, indent=2)
        
        self.logger.info(f"✓ Alerts saved to: {output_path}")
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()


def test_mqtt_subscriber():
    """Test MQTT subscriber functionality"""
    print("="*70)
    print("TESTING MQTT SUBSCRIBER")
    print("="*70)
    
    # Configuration
    BROKER = "broker.hivemq.com"
    PORT = 1883
    LOCATION = "NH16_Sector12"
    
    # Initialize subscriber
    subscriber = MQTTSubscriber(BROKER, PORT, LOCATION)
    
    # Register custom handler
    def custom_handler(alert):
        print(f"[CUSTOM HANDLER] Processed: {alert['topic']}")
    
    subscriber.register_handler('rsri', custom_handler)
    
    # Connect
    subscriber.connect()
    
    if not subscriber.connected:
        print("✗ Failed to connect to MQTT broker")
        return
    
    print("\n✓ Connected to MQTT broker")
    print(f"  Subscribed to topics with location: {LOCATION}")
    print(f"  Listening for alerts... (Press Ctrl+C to stop)")
    print(f"  Run mqtt_publisher.py in another terminal to send test messages")
    
    try:
        # Keep running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n⏹ Stopping subscriber...")
    
    # Statistics
    stats = subscriber.get_statistics()
    print(f"\n✓ Subscriber stopped")
    print(f"  Total messages received: {stats['total']}")
    print(f"  Breakdown: {stats}")
    
    # Save alerts
    if subscriber.alerts:
        subscriber.save_alerts_to_file()
    
    # Disconnect
    subscriber.disconnect()


if __name__ == "__main__":
    test_mqtt_subscriber()
