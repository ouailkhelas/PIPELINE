#!/usr/bin/env python3
"""
IDS Model Prediction Script
Load extracted features and run IDS model predictions
"""

import pandas as pd
import numpy as np
import joblib
import argparse
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IDSPredictor:
    """IDS Model Predictor"""
    
    def __init__(self, model_path):
        """Load the IDS model"""
        logger.info(f"Loading model from {model_path}")
        self.model = joblib.load(model_path)
        logger.info("Model loaded successfully")
        
    def predict(self, features_df):
        """
        Run predictions on features
        
        Args:
            features_df: DataFrame with extracted features
            
        Returns:
            DataFrame with predictions
        """
        logger.info(f"Running predictions on {len(features_df)} samples...")
        
        # Ensure feature order matches training
        expected_features = [
            'SrcTCPBase', 'sTtl', 'sMeanPktSz', 'SrcBytes', 'TotBytes',
            'sHops', 'AckDat', 'Rate', 'TcpRtt', 'SrcWin',
            'DstBytes', 'dMeanPktSz', 'dHops', 'DstTCPBase', 'SynAck',
            'dTtl', 'DstWin', 'Load', 'DstPkts', 'SrcRate'
        ]
        
        # Reorder columns if needed
        if set(expected_features).issubset(set(features_df.columns)):
            features_ordered = features_df[expected_features]
        else:
            logger.warning("Feature mismatch detected, using available features")
            features_ordered = features_df
        
        # Get predictions
        predictions = self.model.predict(features_ordered)
        
        # Get probabilities if available
        if hasattr(self.model, 'predict_proba'):
            probabilities = self.model.predict_proba(features_ordered)
            # Assuming binary classification (normal vs attack)
            attack_prob = probabilities[:, 1] if probabilities.shape[1] > 1 else probabilities[:, 0]
        else:
            attack_prob = None
        
        # Create results dataframe
        results = features_df.copy()
        results['prediction'] = predictions
        
        if attack_prob is not None:
            results['attack_probability'] = attack_prob
        
        # Add classification labels
        label_map = {0: 'Normal', 1: 'Attack'}
        results['classification'] = results['prediction'].map(
            lambda x: label_map.get(x, f'Class_{x}')
        )
        
        return results
    
    def generate_report(self, results_df):
        """Generate summary report"""
        logger.info("\n" + "="*60)
        logger.info("IDS PREDICTION REPORT")
        logger.info("="*60)
        
        total_flows = len(results_df)
        logger.info(f"\nTotal Flows Analyzed: {total_flows}")
        
        # Classification distribution
        logger.info("\nClassification Distribution:")
        class_counts = results_df['classification'].value_counts()
        for class_name, count in class_counts.items():
            percentage = (count / total_flows) * 100
            logger.info(f"  {class_name}: {count} ({percentage:.2f}%)")
        
        # Statistics for attack flows
        if 'attack_probability' in results_df.columns:
            attacks = results_df[results_df['classification'] == 'Attack']
            if len(attacks) > 0:
                logger.info(f"\nAttack Statistics:")
                logger.info(f"  Min Probability: {attacks['attack_probability'].min():.4f}")
                logger.info(f"  Max Probability: {attacks['attack_probability'].max():.4f}")
                logger.info(f"  Mean Probability: {attacks['attack_probability'].mean():.4f}")
        
        logger.info("\n" + "="*60)


def main():
    parser = argparse.ArgumentParser(
        description='Run IDS predictions on extracted features'
    )
    parser.add_argument(
        '--features',
        required=True,
        help='Path to features CSV file'
    )
    parser.add_argument(
        '--model',
        required=True,
        help='Path to trained IDS model (.pkl)'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Path to save predictions'
    )
    parser.add_argument(
        '--report',
        action='store_true',
        help='Generate detailed report'
    )
    
    args = parser.parse_args()
    
    # Load features
    logger.info(f"Loading features from {args.features}")
    features_df = pd.read_csv(args.features)
    logger.info(f"Loaded {len(features_df)} flows with {len(features_df.columns)} features")
    
    # Initialize predictor
    predictor = IDSPredictor(args.model)
    
    # Run predictions
    results_df = predictor.predict(features_df)
    
    # Save results
    logger.info(f"Saving predictions to {args.output}")
    results_df.to_csv(args.output, index=False)
    
    # Generate report
    if args.report:
        predictor.generate_report(results_df)
    
    # Always show basic summary
    logger.info("\nPrediction Summary:")
    print(results_df['classification'].value_counts())


if __name__ == '__main__':
    main()
