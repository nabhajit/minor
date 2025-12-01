"""
STAGE 1: Data Analysis using Pandas
Analyze road accident data from Kaggle dataset
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import json
from typing import Dict, List, Tuple


class RoadAccidentAnalyzer:
    """Analyze road accident data to justify AI system"""
    
    def __init__(self, dataset_path: str):
        self.dataset_path = Path(dataset_path)
        self.insights = {}
        
    def load_data(self) -> Dict[str, pd.DataFrame]:
        """Load all CSV files from the dataset"""
        data = {}
        
        csv_files = {
            'statewise': 'Statewise_Accidents.csv',
            'causes': 'Accident_Cause.csv',
            'vehicles': 'Vehicle_Type_Casualties.csv'
        }
        
        for key, filename in csv_files.items():
            file_path = self.dataset_path / filename
            if file_path.exists():
                data[key] = pd.read_csv(file_path)
                print(f"✓ Loaded {filename}: {data[key].shape}")
            else:
                print(f"✗ File not found: {filename}")
                
        return data
    
    def analyze_year_trends(self, df: pd.DataFrame) -> Dict:
        """Analyze year-wise accident trends"""
        print("\n=== Year-wise Accident Trends ===")
        
        if 'Year' in df.columns and 'Total_Accidents' in df.columns:
            yearly = df.groupby('Year')['Total_Accidents'].sum().reset_index()
            
            growth_rate = yearly['Total_Accidents'].pct_change().mean() * 100
            
            insight = {
                'trend': 'increasing' if growth_rate > 0 else 'decreasing',
                'growth_rate': round(growth_rate, 2),
                'total_accidents': int(yearly['Total_Accidents'].sum()),
                'data': yearly.to_dict('records')
            }
            
            print(f"Trend: {insight['trend'].upper()}")
            print(f"Average Growth Rate: {insight['growth_rate']}%")
            print(f"Total Accidents: {insight['total_accidents']:,}")
            
            self.insights['yearly_trends'] = insight
            return insight
        
        return {}
    
    def analyze_overspeed_impact(self, df: pd.DataFrame) -> Dict:
        """Analyze overspeed accidents contribution"""
        print("\n=== Overspeed Impact Analysis ===")
        
        # Look for overspeed related columns
        overspeed_cols = [col for col in df.columns if 'speed' in col.lower() or 'overspe' in col.lower()]
        
        if overspeed_cols:
            overspeed_col = overspeed_cols[0]
            total_col = 'Total_Accidents' if 'Total_Accidents' in df.columns else df.columns[-1]
            
            overspeed_total = df[overspeed_col].sum()
            total_accidents = df[total_col].sum()
            
            percentage = (overspeed_total / total_accidents) * 100 if total_accidents > 0 else 0
            
            insight = {
                'overspeed_accidents': int(overspeed_total),
                'total_accidents': int(total_accidents),
                'percentage': round(percentage, 2),
                'justification': f"{percentage:.1f}% of accidents involve overspeeding"
            }
            
            print(f"Overspeed Accidents: {insight['overspeed_accidents']:,}")
            print(f"Percentage: {insight['percentage']}%")
            print(f"Justification: {insight['justification']}")
            
            self.insights['overspeed_impact'] = insight
            return insight
        
        return {}
    
    def analyze_helmet_compliance(self, df: pd.DataFrame) -> Dict:
        """Analyze helmet non-usage death rates"""
        print("\n=== Helmet Compliance Analysis ===")
        
        helmet_cols = [col for col in df.columns if 'helmet' in col.lower()]
        
        if helmet_cols:
            helmet_col = helmet_cols[0]
            total_col = [col for col in df.columns if 'death' in col.lower() or 'fatal' in col.lower()]
            
            if total_col:
                no_helmet_deaths = df[helmet_col].sum()
                total_deaths = df[total_col[0]].sum()
                
                percentage = (no_helmet_deaths / total_deaths) * 100 if total_deaths > 0 else 0
                
                insight = {
                    'no_helmet_deaths': int(no_helmet_deaths),
                    'total_deaths': int(total_deaths),
                    'percentage': round(percentage, 2),
                    'justification': f"{percentage:.1f}% of deaths due to no helmet usage"
                }
                
                print(f"No-Helmet Deaths: {insight['no_helmet_deaths']:,}")
                print(f"Percentage: {insight['percentage']}%")
                print(f"Justification: {insight['justification']}")
                
                self.insights['helmet_compliance'] = insight
                return insight
        
        return {}
    
    def analyze_road_conditions(self, df: pd.DataFrame) -> Dict:
        """Analyze pothole and road condition impact"""
        print("\n=== Road Condition Impact Analysis ===")
        
        road_cols = [col for col in df.columns if 'pothole' in col.lower() or 'road' in col.lower()]
        
        if road_cols:
            road_col = road_cols[0]
            road_accidents = df[road_col].sum()
            total_accidents = df['Total_Accidents'].sum() if 'Total_Accidents' in df.columns else df[df.columns[-1]].sum()
            
            percentage = (road_accidents / total_accidents) * 100 if total_accidents > 0 else 0
            
            insight = {
                'road_condition_accidents': int(road_accidents),
                'percentage': round(percentage, 2),
                'justification': f"{percentage:.1f}% of accidents due to poor road conditions"
            }
            
            print(f"Road Condition Accidents: {insight['road_condition_accidents']:,}")
            print(f"Percentage: {insight['percentage']}%")
            
            self.insights['road_conditions'] = insight
            return insight
        
        return {}
    
    def analyze_two_wheeler_vulnerability(self, df: pd.DataFrame) -> Dict:
        """Analyze two-wheeler accident vulnerability"""
        print("\n=== Two-Wheeler Vulnerability Analysis ===")
        
        two_wheeler_cols = [col for col in df.columns if 'two' in col.lower() or 'wheeler' in col.lower() or 'motorcycle' in col.lower()]
        
        if two_wheeler_cols:
            two_wheeler_col = two_wheeler_cols[0]
            two_wheeler_casualties = df[two_wheeler_col].sum()
            total_casualties = df[df.columns[-1]].sum()
            
            percentage = (two_wheeler_casualties / total_casualties) * 100 if total_casualties > 0 else 0
            
            insight = {
                'two_wheeler_casualties': int(two_wheeler_casualties),
                'percentage': round(percentage, 2),
                'justification': f"{percentage:.1f}% of casualties involve two-wheelers"
            }
            
            print(f"Two-Wheeler Casualties: {insight['two_wheeler_casualties']:,}")
            print(f"Percentage: {insight['percentage']}%")
            
            self.insights['two_wheeler_vulnerability'] = insight
            return insight
        
        return {}
    
    def generate_summary_report(self) -> str:
        """Generate comprehensive summary report"""
        report = """
╔══════════════════════════════════════════════════════════════════╗
║     ROAD ACCIDENT DATA ANALYSIS - INSIGHTS SUMMARY              ║
╚══════════════════════════════════════════════════════════════════╝

PROJECT JUSTIFICATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Based on the analysis of road accident data from Kaggle dataset:
"""
        
        for key, insight in self.insights.items():
            report += f"\n{key.replace('_', ' ').title()}:\n"
            report += f"  {insight.get('justification', json.dumps(insight, indent=2))}\n"
        
        report += """
CONCLUSION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

The data clearly demonstrates the critical need for an AI-powered
Road Safety Risk Index System that can:

1. ✓ Detect helmet violations in real-time
2. ✓ Monitor and prevent overspeeding
3. ✓ Identify road hazards like potholes
4. ✓ Provide proactive alerts to prevent accidents

This system addresses the root causes responsible for a significant
percentage of road accidents and fatalities in India.

═══════════════════════════════════════════════════════════════════
"""
        return report
    
    def save_insights(self, output_path: str = "outputs/data_analysis/insights.json"):
        """Save insights to JSON file"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(self.insights, f, indent=2)
        
        print(f"\n✓ Insights saved to: {output_path}")
    
    def save_report(self, output_path: str = "outputs/data_analysis/analysis_report.txt"):
        """Save text report"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        report = self.generate_summary_report()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✓ Report saved to: {output_path}")
        print(report)


def main():
    """Main execution function"""
    print("="*70)
    print("STAGE 1: ROAD ACCIDENT DATA ANALYSIS")
    print("="*70)
    
    # Initialize analyzer
    analyzer = RoadAccidentAnalyzer("datasets/road_accidents_india")
    
    # Load data
    print("\nLoading datasets...")
    data = analyzer.load_data()
    
    if not data:
        print("\n⚠ No data loaded. Please ensure the Kaggle dataset is downloaded")
        print("   Download from: https://www.kaggle.com/datasets/sumansharmadata/road-accidents-india-analysis-dataset")
        print("   Extract to: datasets/road_accidents_india/")
        return
    
    # Perform analyses
    if 'statewise' in data:
        analyzer.analyze_year_trends(data['statewise'])
    
    if 'causes' in data:
        analyzer.analyze_overspeed_impact(data['causes'])
        analyzer.analyze_helmet_compliance(data['causes'])
        analyzer.analyze_road_conditions(data['causes'])
    
    if 'vehicles' in data:
        analyzer.analyze_two_wheeler_vulnerability(data['vehicles'])
    
    # Save results
    analyzer.save_insights()
    analyzer.save_report()
    
    print("\n✓ Data analysis completed successfully!")
    print("  Next Step: Review outputs/data_analysis/ folder")


if __name__ == "__main__":
    main()
