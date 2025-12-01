"""
STAGE 1: Data Analysis for accident.csv
Custom analyzer for your accident dataset
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import json
from datetime import datetime


class CustomAccidentAnalyzer:
    """Analyze your custom accident.csv file"""
    
    def __init__(self, csv_path: str = "data/accident.csv"):
        self.csv_path = csv_path
        self.df = None
        self.insights = {}
        
    def load_data(self):
        """Load accident.csv file"""
        print("="*70)
        print("LOADING ACCIDENT DATA")
        print("="*70)
        
        try:
            self.df = pd.read_csv(self.csv_path)
            print(f"✓ Loaded: {self.csv_path}")
            print(f"  Rows: {len(self.df)}")
            print(f"  Columns: {len(self.df.columns)}")
            print(f"\n📊 Dataset Preview:")
            print(self.df.head())
            print(f"\n📋 Column Names:")
            for i, col in enumerate(self.df.columns, 1):
                print(f"  {i}. {col}")
            
            return True
        except FileNotFoundError:
            print(f"✗ File not found: {self.csv_path}")
            print("  Please ensure accident.csv is in the project root directory")
            return False
        except Exception as e:
            print(f"✗ Error loading file: {e}")
            return False
    
    def get_data_info(self):
        """Display dataset information"""
        print("\n" + "="*70)
        print("DATASET INFORMATION")
        print("="*70)
        
        print(f"\n📊 Data Types:")
        print(self.df.dtypes)
        
        print(f"\n📈 Statistical Summary:")
        print(self.df.describe())
        
        print(f"\n❓ Missing Values:")
        missing = self.df.isnull().sum()
        if missing.sum() > 0:
            print(missing[missing > 0])
        else:
            print("  No missing values!")
        
        return {
            'total_rows': len(self.df),
            'total_columns': len(self.df.columns),
            'columns': list(self.df.columns),
            'data_types': self.df.dtypes.astype(str).to_dict(),
            'missing_values': missing.to_dict()
        }
    
    def analyze_accident_trends(self):
        """Analyze general accident trends"""
        print("\n" + "="*70)
        print("ACCIDENT TRENDS ANALYSIS")
        print("="*70)
        
        insights = {}
        
        # Check for common column names
        date_cols = [col for col in self.df.columns if any(x in col.lower() for x in ['date', 'year', 'time'])]
        count_cols = [col for col in self.df.columns if any(x in col.lower() for x in ['count', 'total', 'accident', 'number'])]
        
        if date_cols:
            print(f"\n📅 Found date column(s): {date_cols}")
            for col in date_cols[:1]:  # Analyze first date column
                print(f"\n  Analyzing: {col}")
                print(f"  Range: {self.df[col].min()} to {self.df[col].max()}")
        
        if count_cols:
            print(f"\n🔢 Found count column(s): {count_cols}")
            for col in count_cols[:1]:  # Analyze first count column
                total = self.df[col].sum() if pd.api.types.is_numeric_dtype(self.df[col]) else len(self.df)
                print(f"  Total in {col}: {total}")
                insights['total_accidents'] = int(total)
        
        self.insights['trends'] = insights
        return insights
    
    def analyze_causes(self):
        """Analyze accident causes if available"""
        print("\n" + "="*70)
        print("ACCIDENT CAUSES ANALYSIS")
        print("="*70)
        
        insights = {}
        
        # Look for cause-related columns
        cause_keywords = ['speed', 'helmet', 'drunk', 'pothole', 'road', 'cause', 'reason', 'factor']
        cause_cols = [col for col in self.df.columns if any(keyword in col.lower() for keyword in cause_keywords)]
        
        if cause_cols:
            print(f"\n🔍 Found cause-related columns:")
            for col in cause_cols:
                print(f"\n  📌 {col}:")
                
                if pd.api.types.is_numeric_dtype(self.df[col]):
                    # Numeric data
                    total = self.df[col].sum()
                    percentage = (total / len(self.df)) * 100 if len(self.df) > 0 else 0
                    print(f"    Total: {total}")
                    print(f"    Percentage: {percentage:.2f}%")
                    insights[col] = {'total': int(total), 'percentage': round(percentage, 2)}
                else:
                    # Categorical data
                    value_counts = self.df[col].value_counts().head(5)
                    print(f"    Top values:")
                    for val, count in value_counts.items():
                        print(f"      - {val}: {count}")
                    insights[col] = value_counts.to_dict()
        else:
            print("\n⚠ No specific cause columns found")
            print("  Analyzing general patterns...")
        
        self.insights['causes'] = insights
        return insights
    
    def analyze_severity(self):
        """Analyze accident severity"""
        print("\n" + "="*70)
        print("SEVERITY ANALYSIS")
        print("="*70)
        
        insights = {}
        
        # Look for severity-related columns
        severity_keywords = ['fatal', 'death', 'injury', 'severe', 'serious', 'minor', 'casualty']
        severity_cols = [col for col in self.df.columns if any(keyword in col.lower() for keyword in severity_keywords)]
        
        if severity_cols:
            print(f"\n⚠️ Found severity columns:")
            for col in severity_cols:
                print(f"\n  🚑 {col}:")
                
                if pd.api.types.is_numeric_dtype(self.df[col]):
                    total = self.df[col].sum()
                    avg = self.df[col].mean()
                    print(f"    Total: {total}")
                    print(f"    Average: {avg:.2f}")
                    insights[col] = {'total': int(total), 'average': round(avg, 2)}
                else:
                    value_counts = self.df[col].value_counts()
                    print(f"    Distribution:")
                    for val, count in value_counts.items():
                        print(f"      - {val}: {count}")
                    insights[col] = value_counts.to_dict()
        
        self.insights['severity'] = insights
        return insights
    
    def generate_project_justification(self):
        """Generate justification for the AI system based on data"""
        print("\n" + "="*70)
        print("PROJECT JUSTIFICATION")
        print("="*70)
        
        justification = []
        
        # Generic justification statements
        justification.append("📊 Based on the accident data analysis:")
        
        if 'trends' in self.insights and 'total_accidents' in self.insights['trends']:
            total = self.insights['trends']['total_accidents']
            justification.append(f"\n✓ Total accidents recorded: {total:,}")
            justification.append(f"  This highlights the urgent need for proactive safety measures")
        
        if 'causes' in self.insights and self.insights['causes']:
            justification.append(f"\n✓ Multiple accident causes identified:")
            for cause, data in list(self.insights['causes'].items())[:3]:
                if isinstance(data, dict) and 'percentage' in data:
                    justification.append(f"  • {cause}: {data['percentage']:.1f}%")
        
        justification.append("\n🎯 OUR AI SYSTEM ADDRESSES:")
        justification.append("  ✅ Helmet violations detection")
        justification.append("  ✅ Speed monitoring and overspeed alerts")
        justification.append("  ✅ Road damage (pothole) identification")
        justification.append("  ✅ Real-time RSRI calculation")
        justification.append("  ✅ Proactive MQTT-based alerts")
        
        justification.append("\n💡 EXPECTED IMPACT:")
        justification.append("  • Early detection of violations")
        justification.append("  • Proactive accident prevention")
        justification.append("  • Data-driven traffic management")
        justification.append("  • Improved road safety")
        
        justification_text = "\n".join(justification)
        print(justification_text)
        
        self.insights['justification'] = justification_text
        return justification_text
    
    def save_results(self):
        """Save analysis results"""
        output_dir = Path("outputs/data_analysis")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save insights as JSON
        insights_file = output_dir / "insights.json"
        with open(insights_file, 'w') as f:
            json.dump(self.insights, f, indent=2, default=str)
        print(f"\n✓ Insights saved to: {insights_file}")
        
        # Save detailed report
        report_file = output_dir / "analysis_report.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("ACCIDENT DATA ANALYSIS REPORT\n")
            f.write("="*70 + "\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Dataset: accident.csv\n\n")
            
            f.write("DATASET OVERVIEW\n")
            f.write("-"*70 + "\n")
            f.write(f"Total Records: {len(self.df)}\n")
            f.write(f"Total Columns: {len(self.df.columns)}\n")
            f.write(f"Columns: {', '.join(self.df.columns)}\n\n")
            
            f.write("PROJECT JUSTIFICATION\n")
            f.write("-"*70 + "\n")
            f.write(self.insights.get('justification', 'See analysis above') + "\n\n")
            
            f.write("="*70 + "\n")
            f.write("END OF REPORT\n")
            f.write("="*70 + "\n")
        
        print(f"✓ Report saved to: {report_file}")
        
        # Create visualization if possible
        try:
            self.create_visualizations(output_dir)
        except Exception as e:
            print(f"⚠ Could not create visualizations: {e}")
    
    def create_visualizations(self, output_dir):
        """Create basic visualizations"""
        print(f"\n📊 Creating visualizations...")
        
        # Set style
        sns.set_style("whitegrid")
        
        # Find numeric columns
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) > 0:
            # Create distribution plot
            fig, axes = plt.subplots(1, min(3, len(numeric_cols)), figsize=(15, 5))
            if len(numeric_cols) == 1:
                axes = [axes]
            
            for i, col in enumerate(numeric_cols[:3]):
                self.df[col].hist(ax=axes[i], bins=20, edgecolor='black')
                axes[i].set_title(f'Distribution of {col}')
                axes[i].set_xlabel(col)
                axes[i].set_ylabel('Frequency')
            
            plt.tight_layout()
            viz_file = output_dir / "distribution.png"
            plt.savefig(viz_file, dpi=300, bbox_inches='tight')
            plt.close()
            print(f"✓ Visualization saved to: {viz_file}")


def main():
    """Main execution"""
    print("""
╔══════════════════════════════════════════════════════════════════╗
║     CUSTOM ACCIDENT DATA ANALYSIS - accident.csv                 ║
╚══════════════════════════════════════════════════════════════════╝
    """)
    
    # Initialize analyzer
    analyzer = CustomAccidentAnalyzer("accident.csv")
    
    # Load data
    if not analyzer.load_data():
        print("\n⚠ Please add accident.csv to the project root directory")
        return
    
    # Perform analyses
    analyzer.get_data_info()
    analyzer.analyze_accident_trends()
    analyzer.analyze_causes()
    analyzer.analyze_severity()
    analyzer.generate_project_justification()
    
    # Save results
    analyzer.save_results()
    
    print("\n" + "="*70)
    print("✓ DATA ANALYSIS COMPLETED SUCCESSFULLY!")
    print("="*70)
    print("\n📁 Output Files:")
    print("  • outputs/data_analysis/insights.json")
    print("  • outputs/data_analysis/analysis_report.txt")
    print("\n🎯 Next Step: Review the analysis results and run the detection system")
    print("  Command: python main.py")
    print("="*70)


if __name__ == "__main__":
    main()
