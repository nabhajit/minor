"""
STAGE 5: Streamlit Dashboard for Road Safety Risk Index System
Real-time visualization of detections, RSRI scores, and alerts
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from datetime import datetime, timedelta
import time
from pathlib import Path
import sys

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from mqtt_system.mqtt_subscriber import MQTTSubscriber
from utils.helpers import load_config


# Page configuration
st.set_page_config(
    page_title="Road Safety Risk Index Dashboard",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .risk-high {
        color: #ff4b4b;
        font-weight: bold;
    }
    .risk-medium {
        color: #ffa500;
        font-weight: bold;
    }
    .risk-low {
        color: #00cc00;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def init_mqtt_subscriber():
    """Initialize MQTT subscriber (cached)"""
    config = load_config()
    mqtt_config = config['mqtt']
    subscriber = MQTTSubscriber(
        broker=mqtt_config['broker'],
        port=mqtt_config['port'],
        location=config['project']['location']
    )
    subscriber.connect()
    return subscriber


def get_risk_color(risk_level):
    """Get color based on risk level"""
    colors = {
        'Safe': '#00cc00',
        'Low': '#90ee90',
        'Medium': '#ffa500',
        'High': '#ff4b4b',
        'Critical': '#8b0000'
    }
    return colors.get(risk_level, '#808080')


def create_rsri_gauge(rsri_value, risk_level):
    """Create RSRI gauge chart"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=rsri_value,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': f"RSRI - {risk_level}"},
        delta={'reference': 0.5},
        gauge={
            'axis': {'range': [None, 1]},
            'bar': {'color': get_risk_color(risk_level)},
            'steps': [
                {'range': [0, 0.3], 'color': "lightgreen"},
                {'range': [0.3, 0.6], 'color': "yellow"},
                {'range': [0.6, 0.8], 'color': "orange"},
                {'range': [0.8, 1], 'color': "red"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 0.8
            }
        }
    ))
    
    fig.update_layout(height=300)
    return fig


def create_component_chart(components):
    """Create component risk breakdown chart"""
    df = pd.DataFrame({
        'Component': ['Helmet Risk', 'Speed Risk', 'Pothole Risk'],
        'Risk Score': [
            components.get('helmet_risk', 0),
            components.get('speed_risk', 0),
            components.get('pothole_risk', 0)
        ]
    })
    
    fig = px.bar(df, x='Component', y='Risk Score',
                 color='Risk Score',
                 color_continuous_scale=['green', 'yellow', 'orange', 'red'],
                 range_color=[0, 1])
    
    fig.update_layout(height=300, showlegend=False)
    return fig


def create_timeline_chart(alerts):
    """Create alerts timeline"""
    if not alerts:
        return None
    
    df = pd.DataFrame([{
        'time': datetime.strptime(alert['received_at'], "%Y-%m-%d %H:%M:%S"),
        'type': alert['topic'].split('/')[-2],
        'risk': alert['payload'].get('risk_level', 'Unknown')
    } for alert in alerts[-50:]])
    
    fig = px.scatter(df, x='time', y='type', color='risk',
                    color_discrete_map={
                        'High': 'red',
                        'Medium': 'orange',
                        'Low': 'green'
                    },
                    title="Recent Alerts Timeline")
    
    fig.update_layout(height=300)
    return fig


def create_statistics_pie(stats):
    """Create alert distribution pie chart"""
    data = {
        'Helmet': stats.get('helmet', 0),
        'Overspeed': stats.get('overspeed', 0),
        'Pothole': stats.get('pothole', 0)
    }
    
    df = pd.DataFrame.from_dict(data, orient='index', columns=['Count'])
    df = df[df['Count'] > 0]
    
    if df.empty:
        return None
    
    fig = px.pie(df, values='Count', names=df.index,
                title="Alert Distribution")
    
    fig.update_layout(height=300)
    return fig


def main():
    """Main dashboard application"""
    
    # Header
    st.title("🚗 Road Safety Risk Index Dashboard")
    st.markdown("**AI-Powered Real-Time Monitoring System**")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ System Configuration")
        
        # Load config
        config = load_config()
        
        location = st.text_input("Location", value=config['project']['location'])
        st.markdown("---")
        
        # MQTT Status
        st.subheader("📡 MQTT Connection")
        mqtt_broker = st.text_input("Broker", value=config['mqtt']['broker'])
        mqtt_port = st.number_input("Port", value=config['mqtt']['port'])
        
        if st.button("🔄 Refresh Connection"):
            st.cache_resource.clear()
            st.success("Connection refreshed!")
        
        st.markdown("---")
        
        # Alert filters
        st.subheader("🔔 Alert Filters")
        show_helmet = st.checkbox("Helmet Violations", value=True)
        show_speed = st.checkbox("Overspeeding", value=True)
        show_pothole = st.checkbox("Potholes", value=True)
        show_rsri = st.checkbox("RSRI Updates", value=True)
        
        st.markdown("---")
        
        # Auto-refresh
        auto_refresh = st.checkbox("Auto Refresh", value=True)
        if auto_refresh:
            refresh_rate = st.slider("Refresh Rate (seconds)", 1, 10, 3)
    
    # Initialize MQTT subscriber
    try:
        subscriber = init_mqtt_subscriber()
        mqtt_status = "🟢 Connected"
    except Exception as e:
        mqtt_status = f"🔴 Disconnected: {str(e)}"
        subscriber = None
    
    st.sidebar.info(mqtt_status)
    
    # Main content
    if subscriber is None:
        st.error("❌ Cannot connect to MQTT broker. Please check configuration.")
        return
    
    # Get latest data
    alerts = subscriber.get_alerts()
    stats = subscriber.get_statistics()
    
    # Get latest RSRI
    rsri_alerts = [a for a in alerts if 'rsri' in a['topic']]
    latest_rsri = rsri_alerts[-1]['payload'] if rsri_alerts else None
    
    # Top metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Alerts", stats['total'], 
                 delta=f"+{stats['total']}" if stats['total'] > 0 else None)
    
    with col2:
        st.metric("Helmet Violations", stats['helmet'],
                 delta_color="inverse")
    
    with col3:
        st.metric("Speed Violations", stats['overspeed'],
                 delta_color="inverse")
    
    with col4:
        st.metric("Potholes Detected", stats['pothole'],
                 delta_color="inverse")
    
    st.markdown("---")
    
    # RSRI Section
    if latest_rsri:
        st.header("📊 Current Road Safety Risk Index")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            # RSRI Gauge
            rsri_value = latest_rsri.get('rsri_score', 0)
            risk_level = latest_rsri.get('risk_level', 'Unknown')
            
            fig_gauge = create_rsri_gauge(rsri_value, risk_level)
            st.plotly_chart(fig_gauge, use_container_width=True)
            
            # Dominant risk
            dominant = latest_rsri.get('dominant_risk', 'N/A')
            st.info(f"**Primary Risk Factor:** {dominant}")
        
        with col2:
            # Component breakdown
            components = latest_rsri.get('components', {})
            fig_components = create_component_chart(components)
            st.plotly_chart(fig_components, use_container_width=True)
            
            # Recommendations
            recommendations = latest_rsri.get('recommendations', [])
            if recommendations:
                st.subheader("⚠️ Recommendations")
                for rec in recommendations[:3]:
                    st.warning(rec)
    else:
        st.info("⏳ Waiting for RSRI data...")
    
    st.markdown("---")
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        # Alert distribution
        st.subheader("📈 Alert Distribution")
        fig_pie = create_statistics_pie(stats)
        if fig_pie:
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No alerts yet")
    
    with col2:
        # Timeline
        st.subheader("⏱️ Recent Activity")
        fig_timeline = create_timeline_chart(alerts)
        if fig_timeline:
            st.plotly_chart(fig_timeline, use_container_width=True)
        else:
            st.info("No recent alerts")
    
    st.markdown("---")
    
    # Recent Alerts Table
    st.header("📋 Recent Alerts Log")
    
    # Filter alerts
    filtered_alerts = []
    for alert in alerts[-20:]:
        topic = alert['topic']
        if (show_helmet and 'helmet' in topic) or \
           (show_speed and 'overspeed' in topic) or \
           (show_pothole and 'pothole' in topic) or \
           (show_rsri and 'rsri' in topic):
            filtered_alerts.append(alert)
    
    if filtered_alerts:
        # Create table data
        table_data = []
        for alert in reversed(filtered_alerts):
            payload = alert['payload']
            table_data.append({
                'Time': alert['received_at'],
                'Type': alert['topic'].split('/')[-2].upper(),
                'Location': payload.get('location', 'N/A'),
                'Risk Level': payload.get('risk_level', 'N/A'),
                'Details': str(payload.get('violation', payload.get('issue', 'N/A')))
            })
        
        df_alerts = pd.DataFrame(table_data)
        
        # Apply styling
        def highlight_risk(row):
            risk = row['Risk Level']
            if risk == 'High' or risk == 'Critical':
                return ['background-color: #ff4b4b; color: white'] * len(row)
            elif risk == 'Medium':
                return ['background-color: #ffa500; color: white'] * len(row)
            else:
                return [''] * len(row)
        
        st.dataframe(df_alerts.style.apply(highlight_risk, axis=1), 
                    use_container_width=True, height=400)
    else:
        st.info("No alerts matching current filters")
    
    # Export options
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("💾 Export Alerts to JSON"):
            subscriber.save_alerts_to_file()
            st.success("✅ Alerts exported to outputs/alerts/alerts_log.json")
    
    with col2:
        if st.button("🔄 Clear Alert History"):
            subscriber.alerts.clear()
            st.success("✅ Alert history cleared")
    
    with col3:
        st.download_button(
            label="📥 Download CSV",
            data=df_alerts.to_csv(index=False) if filtered_alerts else "",
            file_name=f"alerts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            disabled=not filtered_alerts
        )
    
    # Auto-refresh
    if auto_refresh:
        time.sleep(refresh_rate)
        st.rerun()


if __name__ == "__main__":
    main()
