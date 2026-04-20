#!/usr/bin/env python3
"""
Feature Analysis and Visualization
Analyze extracted features and generate visualizations
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import argparse
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)


class FeatureAnalyzer:
    """Analyze and visualize extracted features"""
    
    def __init__(self, features_path):
        """Load features for analysis"""
        logger.info(f"Loading features from {features_path}")
        self.df = pd.read_csv(features_path)
        logger.info(f"Loaded {len(self.df)} samples with {len(self.df.columns)} features")
    
    def plot_feature_distributions(self, output_dir):
        """Plot distribution of each feature"""
        logger.info("Plotting feature distributions...")
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Calculate grid size
        n_features = len(self.df.columns)
        n_cols = 4
        n_rows = (n_features + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(20, n_rows * 4))
        axes = axes.flatten()
        
        for idx, col in enumerate(self.df.columns):
            ax = axes[idx]
            
            # Remove outliers for better visualization
            data = self.df[col]
            q1, q3 = data.quantile([0.25, 0.75])
            iqr = q3 - q1
            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr
            filtered_data = data[(data >= lower) & (data <= upper)]
            
            # Plot histogram
            ax.hist(filtered_data, bins=50, alpha=0.7, edgecolor='black')
            ax.set_title(f'{col}', fontsize=10)
            ax.set_xlabel('Value')
            ax.set_ylabel('Frequency')
            ax.grid(True, alpha=0.3)
        
        # Hide empty subplots
        for idx in range(n_features, len(axes)):
            axes[idx].axis('off')
        
        plt.tight_layout()
        plt.savefig(output_dir / 'feature_distributions.png', dpi=300, bbox_inches='tight')
        logger.info(f"Saved: {output_dir / 'feature_distributions.png'}")
        plt.close()
    
    def plot_correlation_matrix(self, output_dir):
        """Plot feature correlation matrix"""
        logger.info("Computing correlation matrix...")
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Compute correlation
        corr = self.df.corr()
        
        # Plot heatmap
        plt.figure(figsize=(16, 14))
        sns.heatmap(
            corr,
            annot=False,
            cmap='coolwarm',
            center=0,
            vmin=-1,
            vmax=1,
            square=True,
            linewidths=0.5
        )
        plt.title('Feature Correlation Matrix', fontsize=16, pad=20)
        plt.tight_layout()
        plt.savefig(output_dir / 'correlation_matrix.png', dpi=300, bbox_inches='tight')
        logger.info(f"Saved: {output_dir / 'correlation_matrix.png'}")
        plt.close()
        
        # Find highly correlated pairs
        logger.info("\nHighly Correlated Feature Pairs (|r| > 0.8):")
        corr_pairs = []
        for i in range(len(corr.columns)):
            for j in range(i+1, len(corr.columns)):
                if abs(corr.iloc[i, j]) > 0.8:
                    corr_pairs.append((
                        corr.columns[i],
                        corr.columns[j],
                        corr.iloc[i, j]
                    ))
        
        for feat1, feat2, r in sorted(corr_pairs, key=lambda x: abs(x[2]), reverse=True):
            logger.info(f"  {feat1} <-> {feat2}: {r:.3f}")
    
    def plot_feature_importance_comparison(self, output_dir):
        """Plot features by their importance"""
        logger.info("Plotting feature importance...")
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Importance scores from NIDD 5G
        importance_scores = {
            'SrcTCPBase': 0.1011,
            'sTtl': 0.0841,
            'sMeanPktSz': 0.0811,
            'SrcBytes': 0.0792,
            'TotBytes': 0.0782,
            'sHops': 0.0587,
            'AckDat': 0.0509,
            'Rate': 0.0449,
            'TcpRtt': 0.0437,
            'SrcWin': 0.0402,
            'DstBytes': 0.0340,
            'dMeanPktSz': 0.0318,
            'dHops': 0.0314,
            'DstTCPBase': 0.0235,
            'SynAck': 0.0230,
            'dTtl': 0.0211,
            'DstWin': 0.0197,
            'Load': 0.0150,
            'DstPkts': 0.0149,
            'SrcRate': 0.0149
        }
        
        # Create plot
        features = list(importance_scores.keys())
        importances = list(importance_scores.values())
        
        plt.figure(figsize=(12, 8))
        bars = plt.barh(features, importances, color='steelblue', edgecolor='black')
        
        # Color top 5 features differently
        for i in range(5):
            bars[i].set_color('coral')
        
        plt.xlabel('Importance Score', fontsize=12)
        plt.ylabel('Feature', fontsize=12)
        plt.title('NIDD 5G Feature Importance Scores', fontsize=14, pad=20)
        plt.grid(axis='x', alpha=0.3)
        plt.tight_layout()
        plt.savefig(output_dir / 'feature_importance.png', dpi=300, bbox_inches='tight')
        logger.info(f"Saved: {output_dir / 'feature_importance.png'}")
        plt.close()
    
    def generate_statistics_report(self, output_dir):
        """Generate comprehensive statistics report"""
        logger.info("Generating statistics report...")
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        report = []
        report.append("="*70)
        report.append("FEATURE STATISTICS REPORT")
        report.append("="*70)
        report.append(f"\nDataset: {len(self.df)} samples\n")
        
        for col in self.df.columns:
            report.append(f"\n{col}")
            report.append("-" * 50)
            stats = self.df[col].describe()
            for stat_name, stat_value in stats.items():
                report.append(f"  {stat_name:10s}: {stat_value:15.4f}")
            
            # Additional statistics
            report.append(f"  {'skewness':10s}: {self.df[col].skew():15.4f}")
            report.append(f"  {'kurtosis':10s}: {self.df[col].kurtosis():15.4f}")
            report.append(f"  {'zeros':10s}: {(self.df[col] == 0).sum():15d}")
        
        report.append("\n" + "="*70)
        
        # Save report
        report_text = '\n'.join(report)
        report_path = output_dir / 'statistics_report.txt'
        with open(report_path, 'w') as f:
            f.write(report_text)
        
        logger.info(f"Saved: {report_path}")
        print(report_text)


def main():
    parser = argparse.ArgumentParser(
        description='Analyze and visualize extracted features'
    )
    parser.add_argument(
        '--features',
        required=True,
        help='Path to features CSV file'
    )
    parser.add_argument(
        '--output-dir',
        default='./visualizations',
        help='Directory to save visualizations'
    )
    
    args = parser.parse_args()
    
    # Initialize analyzer
    analyzer = FeatureAnalyzer(args.features)
    
    # Generate visualizations
    analyzer.plot_feature_distributions(args.output_dir)
    analyzer.plot_correlation_matrix(args.output_dir)
    analyzer.plot_feature_importance_comparison(args.output_dir)
    analyzer.generate_statistics_report(args.output_dir)
    
    logger.info(f"\nAll visualizations saved to: {args.output_dir}")


if __name__ == '__main__':
    main()
