"""
STAGE 3: Road Safety Risk Index (RSRI) Calculator
Combines helmet, speed, and pothole risks into unified index
"""

import numpy as np
from typing import Dict, List, Tuple
import logging


class RoadSafetyRiskIndex:
    """Calculate and manage Road Safety Risk Index"""
    
    def __init__(self, alpha: float = 0.35, beta: float = 0.40, gamma: float = 0.25):
        """
        Initialize RSRI calculator
        
        Args:
            alpha: Weight for helmet risk (default: 0.35)
            beta: Weight for speed risk (default: 0.40)
            gamma: Weight for pothole risk (default: 0.25)
        
        Note: alpha + beta + gamma should equal 1.0
        """
        # Normalize weights
        total = alpha + beta + gamma
        self.alpha = alpha / total
        self.beta = beta / total
        self.gamma = gamma / total
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"✓ RSRI Weights - Helmet: {self.alpha:.2f}, "
                        f"Speed: {self.beta:.2f}, Pothole: {self.gamma:.2f}")
        
        # Risk thresholds
        self.thresholds = {
            'low': 0.3,
            'medium': 0.6,
            'high': 0.8
        }
        
        # History tracking
        self.risk_history = []
        
    def calculate(self, helmet_risk: float, speed_risk: float, 
                  pothole_risk: float) -> Dict:
        """
        Calculate Road Safety Risk Index
        
        Formula: RSRI = α(HR) + β(SR) + γ(PR)
        
        Args:
            helmet_risk: Helmet violation risk (0-1)
            speed_risk: Overspeeding risk (0-1)
            pothole_risk: Road damage risk (0-1)
            
        Returns:
            Dictionary with RSRI and component scores
        """
        # Calculate weighted RSRI
        rsri = (self.alpha * helmet_risk + 
                self.beta * speed_risk + 
                self.gamma * pothole_risk)
        
        # Ensure bounded [0, 1]
        rsri = np.clip(rsri, 0.0, 1.0)
        
        # Determine risk level
        risk_level = self._get_risk_level(rsri)
        
        # Create result
        result = {
            'rsri': round(rsri, 3),
            'risk_level': risk_level,
            'components': {
                'helmet_risk': round(helmet_risk, 3),
                'speed_risk': round(speed_risk, 3),
                'pothole_risk': round(pothole_risk, 3)
            },
            'weights': {
                'alpha': self.alpha,
                'beta': self.beta,
                'gamma': self.gamma
            },
            'breakdown': {
                'helmet_contribution': round(self.alpha * helmet_risk, 3),
                'speed_contribution': round(self.beta * speed_risk, 3),
                'pothole_contribution': round(self.gamma * pothole_risk, 3)
            }
        }
        
        # Store in history
        self.risk_history.append(result)
        
        return result
    
    def _get_risk_level(self, rsri: float) -> str:
        """
        Determine risk level category
        
        Args:
            rsri: Risk index value
            
        Returns:
            Risk level (Safe, Low, Medium, High, Critical)
        """
        if rsri < self.thresholds['low']:
            return 'Safe'
        elif rsri < self.thresholds['medium']:
            return 'Low'
        elif rsri < self.thresholds['high']:
            return 'Medium'
        else:
            return 'High'
    
    def get_dominant_risk(self, rsri_result: Dict) -> str:
        """
        Identify the dominant risk factor
        
        Args:
            rsri_result: RSRI calculation result
            
        Returns:
            Name of dominant risk factor
        """
        contributions = rsri_result['breakdown']
        
        max_contribution = max(contributions.values())
        
        for factor, value in contributions.items():
            if value == max_contribution:
                return factor.replace('_contribution', '').upper()
        
        return 'UNKNOWN'
    
    def get_recommendations(self, rsri_result: Dict) -> List[str]:
        """
        Generate actionable recommendations based on RSRI
        
        Args:
            rsri_result: RSRI calculation result
            
        Returns:
            List of recommendations
        """
        recommendations = []
        components = rsri_result['components']
        
        # Helmet-based recommendations
        if components['helmet_risk'] > 0.5:
            recommendations.append("⚠ HIGH HELMET VIOLATIONS: Deploy traffic police at this location")
            recommendations.append("📢 Increase helmet awareness campaigns")
        
        # Speed-based recommendations
        if components['speed_risk'] > 0.5:
            recommendations.append("⚠ OVERSPEEDING DETECTED: Install speed breakers")
            recommendations.append("📹 Deploy speed cameras for enforcement")
        
        # Pothole-based recommendations
        if components['pothole_risk'] > 0.5:
            recommendations.append("⚠ ROAD DAMAGE CRITICAL: Schedule immediate road maintenance")
            recommendations.append("🚧 Place warning signs for potholes")
        
        # Overall risk recommendations
        if rsri_result['risk_level'] in ['High', 'Critical']:
            recommendations.append("🚨 CRITICAL ZONE: Increase police patrolling")
            recommendations.append("📊 Mark as high-priority accident-prone zone")
        
        return recommendations
    
    def calculate_average_rsri(self, window: int = 10) -> float:
        """
        Calculate moving average RSRI
        
        Args:
            window: Number of recent readings to average
            
        Returns:
            Average RSRI
        """
        if not self.risk_history:
            return 0.0
        
        recent = self.risk_history[-window:]
        avg_rsri = np.mean([r['rsri'] for r in recent])
        
        return round(avg_rsri, 3)
    
    def get_trend(self, window: int = 10) -> str:
        """
        Determine if risk is increasing or decreasing
        
        Args:
            window: Window size for trend analysis
            
        Returns:
            Trend direction (Increasing, Stable, Decreasing)
        """
        if len(self.risk_history) < 2:
            return 'Insufficient Data'
        
        recent = self.risk_history[-window:]
        
        if len(recent) < 2:
            return 'Insufficient Data'
        
        rsri_values = [r['rsri'] for r in recent]
        
        # Linear regression slope
        x = np.arange(len(rsri_values))
        slope = np.polyfit(x, rsri_values, 1)[0]
        
        if slope > 0.01:
            return 'Increasing ⬆'
        elif slope < -0.01:
            return 'Decreasing ⬇'
        else:
            return 'Stable ➡'
    
    def reset_history(self):
        """Clear risk history"""
        self.risk_history.clear()
    
    def update_weights(self, alpha: float = None, beta: float = None, gamma: float = None):
        """
        Update RSRI weights dynamically
        
        Args:
            alpha: New helmet weight (optional)
            beta: New speed weight (optional)
            gamma: New pothole weight (optional)
        """
        if alpha is not None:
            self.alpha = alpha
        if beta is not None:
            self.beta = beta
        if gamma is not None:
            self.gamma = gamma
        
        # Normalize
        total = self.alpha + self.beta + self.gamma
        self.alpha /= total
        self.beta /= total
        self.gamma /= total
        
        self.logger.info(f"✓ Updated RSRI Weights - Helmet: {self.alpha:.2f}, "
                        f"Speed: {self.beta:.2f}, Pothole: {self.gamma:.2f}")


def example_usage():
    """Example usage of RSRI calculator"""
    print("="*70)
    print("ROAD SAFETY RISK INDEX CALCULATOR - EXAMPLE")
    print("="*70)
    
    # Initialize RSRI calculator
    rsri_calc = RoadSafetyRiskIndex(alpha=0.35, beta=0.40, gamma=0.25)
    
    # Example scenarios
    scenarios = [
        {
            'name': 'Scenario 1: Safe Road',
            'helmet_risk': 0.1,
            'speed_risk': 0.2,
            'pothole_risk': 0.1
        },
        {
            'name': 'Scenario 2: High Helmet Violations',
            'helmet_risk': 0.9,
            'speed_risk': 0.3,
            'pothole_risk': 0.2
        },
        {
            'name': 'Scenario 3: Dangerous Overspeeding',
            'helmet_risk': 0.4,
            'speed_risk': 0.95,
            'pothole_risk': 0.3
        },
        {
            'name': 'Scenario 4: Critical Road Damage',
            'helmet_risk': 0.3,
            'speed_risk': 0.4,
            'pothole_risk': 0.9
        },
        {
            'name': 'Scenario 5: Multiple High Risks',
            'helmet_risk': 0.8,
            'speed_risk': 0.85,
            'pothole_risk': 0.75
        }
    ]
    
    # Calculate RSRI for each scenario
    for scenario in scenarios:
        print(f"\n{scenario['name']}")
        print("-" * 70)
        
        result = rsri_calc.calculate(
            helmet_risk=scenario['helmet_risk'],
            speed_risk=scenario['speed_risk'],
            pothole_risk=scenario['pothole_risk']
        )
        
        print(f"RSRI Score: {result['rsri']} ({result['risk_level']})")
        print(f"Components: Helmet={result['components']['helmet_risk']}, "
              f"Speed={result['components']['speed_risk']}, "
              f"Pothole={result['components']['pothole_risk']}")
        print(f"Dominant Risk: {rsri_calc.get_dominant_risk(result)}")
        
        print("\nRecommendations:")
        for rec in rsri_calc.get_recommendations(result):
            print(f"  {rec}")
    
    # Show trend
    print("\n" + "="*70)
    print(f"Average RSRI: {rsri_calc.calculate_average_rsri()}")
    print(f"Trend: {rsri_calc.get_trend()}")
    print("="*70)


if __name__ == "__main__":
    example_usage()
