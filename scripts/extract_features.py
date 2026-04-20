#!/usr/bin/env python3
"""
PCAP Feature Extractor for IDS Model
Extracts features from PCAP files using CICFlowMeter and maps them to NIDD 5G features
"""

import pandas as pd
import numpy as np
import yaml
import json
import os
import sys
from pathlib import Path
import argparse
import logging
import glob

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FeatureExtractor:
    """Extract and map features from CICFlowMeter output to NIDD 5G format"""
    
    def __init__(self, mapping_config_path):
        """
        Initialize feature extractor
        
        Args:
            mapping_config_path: Path to YAML configuration file
        """
        with open(mapping_config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.feature_mapping = self.config['feature_mapping']
        self.default_values = self.config['default_values']
        
    def load_cic_csv(self, csv_path):
        """Load CICFlowMeter CSV output"""
        logger.info(f"Loading CICFlowMeter output from {csv_path}")
        
        try:
            # Handle glob patterns
            csv_files = glob.glob(csv_path)
            if not csv_files:
                raise FileNotFoundError(f"No CSV files found matching pattern: {csv_path}")
            
            # Load and combine all matching CSV files
            dfs = []
            for csv_file in csv_files:
                logger.info(f"Loading {csv_file}")
                df = pd.read_csv(csv_file)
                dfs.append(df)
            
            # Combine all dataframes
            combined_df = pd.concat(dfs, ignore_index=True)
            logger.info(f"Loaded {len(combined_df)} flows from {len(csv_files)} CSV files")
            logger.info(f"Available columns: {combined_df.columns.tolist()[:10]}...")
            return combined_df
        except Exception as e:
            logger.error(f"Error loading CSV: {e}")
            raise
    
    def compute_feature(self, row, feature_name, feature_config):
        """
        Compute a single feature based on mapping configuration
        
        Args:
            row: DataFrame row with CICFlowMeter features
            feature_name: Name of target feature
            feature_config: Configuration for this feature
            
        Returns:
            Computed feature value
        """
        computation = feature_config.get('computation', 'direct')
        cic_features = feature_config.get('cic_features', [])
        
        try:
            if computation == 'direct':
                # Direct mapping
                if len(cic_features) > 0 and cic_features[0] in row:
                    value = row[cic_features[0]]
                    return float(value) if pd.notna(value) else self.default_values[feature_name]
                    
            elif computation == 'sum':
                # Sum of multiple features
                values = [row.get(f, 0) for f in cic_features if f in row]
                return sum([float(v) if pd.notna(v) else 0 for v in values])
                
            elif computation == 'multiply':
                # Multiply features
                result = 1.0
                for f in cic_features:
                    if f in row:
                        val = row[f]
                        result *= float(val) if pd.notna(val) else 0
                return result
                
            elif computation == 'weighted_sum':
                # Weighted sum
                weights = feature_config.get('weights', [1.0] * len(cic_features))
                values = []
                for f, w in zip(cic_features, weights):
                    if f in row:
                        val = row[f]
                        values.append(float(val) * w if pd.notna(val) else 0)
                return sum(values)
                
            elif computation == 'ratio':
                # Ratio of two features
                if len(cic_features) >= 2:
                    numerator = row.get(cic_features[0], 0)
                    denominator = row.get(cic_features[1], 1)
                    if pd.notna(numerator) and pd.notna(denominator) and denominator != 0:
                        return float(numerator) / float(denominator)
                        
            elif computation == 'hops_from_ttl':
                # Calculate hops from TTL
                max_ttl = feature_config.get('max_ttl', 64)
                if len(cic_features) > 0 and cic_features[0] in row:
                    ttl = row[cic_features[0]]
                    if pd.notna(ttl):
                        return max(0, max_ttl - float(ttl))
                        
        except Exception as e:
            logger.warning(f"Error computing {feature_name}: {e}")
        
        # Return default if computation fails
        return self.default_values.get(feature_name, 0)
    
    def extract_features(self, cic_df):
        """
        Extract all mapped features from CICFlowMeter dataframe
        
        Args:
            cic_df: DataFrame with CICFlowMeter features
            
        Returns:
            DataFrame with NIDD 5G features
        """
        logger.info("Extracting and mapping features...")
        
        # Create output dataframe
        output_data = []
        
        for idx, row in cic_df.iterrows():
            flow_features = {}
            
            # Compute each target feature
            for feature_name, feature_config in self.feature_mapping.items():
                flow_features[feature_name] = self.compute_feature(
                    row, feature_name, feature_config
                )
            
            output_data.append(flow_features)
            
            if (idx + 1) % 1000 == 0:
                logger.info(f"Processed {idx + 1} flows...")
        
        result_df = pd.DataFrame(output_data)
        logger.info(f"Extracted {len(result_df)} flows with {len(result_df.columns)} features")
        
        return result_df
    
    def normalize_features(self, df, scaler=None):
        """
        Normalize features (optional preprocessing step)
        
        Args:
            df: DataFrame with features
            scaler: Pre-fitted scaler (optional)
            
        Returns:
            Normalized DataFrame, scaler
        """
        from sklearn.preprocessing import StandardScaler
        
        if scaler is None:
            scaler = StandardScaler()
            normalized = scaler.fit_transform(df)
        else:
            normalized = scaler.transform(df)
        
        normalized_df = pd.DataFrame(
            normalized,
            columns=df.columns,
            index=df.index
        )
        
        return normalized_df, scaler
    
    def save_features(self, df, output_path, format='csv'):
        """Save extracted features to file"""
        logger.info(f"Saving features to {output_path}")
        
        if format == 'csv':
            df.to_csv(output_path, index=False)
        elif format == 'json':
            df.to_json(output_path, orient='records', indent=2)
        elif format == 'parquet':
            df.to_parquet(output_path, index=False)
        
        logger.info(f"Features saved successfully")


def main():
    parser = argparse.ArgumentParser(
        description='Extract IDS features from PCAP files'
    )
    parser.add_argument(
        '--cic-csv',
        required=True,
        help='Path to CICFlowMeter CSV output'
    )
    parser.add_argument(
        '--config',
        default='/app/config/feature_mapping.yaml',
        help='Path to feature mapping configuration'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Path to save extracted features'
    )
    parser.add_argument(
        '--format',
        choices=['csv', 'json', 'parquet'],
        default='csv',
        help='Output format'
    )
    parser.add_argument(
        '--normalize',
        action='store_true',
        help='Normalize features'
    )
    
    args = parser.parse_args()
    
    # Initialize extractor
    extractor = FeatureExtractor(args.config)
    
    # Load CICFlowMeter output
    cic_df = extractor.load_cic_csv(args.cic_csv)
    
    # Extract features
    features_df = extractor.extract_features(cic_df)
    
    # Optional normalization
    if args.normalize:
        logger.info("Normalizing features...")
        features_df, scaler = extractor.normalize_features(features_df)
        
        # Save scaler
        import joblib
        scaler_path = args.output.replace('.csv', '_scaler.pkl')
        joblib.dump(scaler, scaler_path)
        logger.info(f"Scaler saved to {scaler_path}")
    
    # Save features
    extractor.save_features(features_df, args.output, args.format)
    
    # Print summary statistics
    logger.info("\n=== Feature Statistics ===")
    print(features_df.describe())
    
    logger.info("\n=== Sample Features ===")
    print(features_df.head())


if __name__ == '__main__':
    main()
