#!/usr/bin/env python3
"""
Feature Validation Script
Validates that extracted features match NIDD 5G specification
"""

import pandas as pd
import numpy as np
import argparse
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FeatureValidator:
    """Validate extracted features against NIDD 5G specification"""
    
    # Expected features with their importance scores
    EXPECTED_FEATURES = {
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
    
    def __init__(self, features_path):
        """Load features for validation"""
        self.features_path = features_path
        self.df = pd.read_csv(features_path)
        self.errors = []
        self.warnings = []
        
    def validate_schema(self):
        """Validate feature names and count"""
        logger.info("Validating schema...")
        
        # Check feature count
        expected_count = len(self.EXPECTED_FEATURES)
        actual_count = len(self.df.columns)
        
        if actual_count != expected_count:
            self.errors.append(
                f"Feature count mismatch: expected {expected_count}, got {actual_count}"
            )
        else:
            logger.info(f"✓ Correct feature count: {actual_count}")
        
        # Check feature names
        expected_names = set(self.EXPECTED_FEATURES.keys())
        actual_names = set(self.df.columns)
        
        missing = expected_names - actual_names
        extra = actual_names - expected_names
        
        if missing:
            self.errors.append(f"Missing features: {missing}")
        
        if extra:
            self.warnings.append(f"Extra features: {extra}")
        
        if not missing and not extra:
            logger.info("✓ All feature names correct")
        
        # Check feature order (important for model input)
        expected_order = list(self.EXPECTED_FEATURES.keys())
        actual_order = list(self.df.columns)
        
        if actual_order != expected_order:
            self.warnings.append(
                "Feature order differs from importance ranking. "
                "This may affect model performance."
            )
        else:
            logger.info("✓ Features in correct order")
    
    def validate_data_quality(self):
        """Validate data quality"""
        logger.info("Validating data quality...")
        
        # Check for missing values
        missing = self.df.isnull().sum()
        if missing.any():
            for col in missing[missing > 0].index:
                self.errors.append(
                    f"Missing values in {col}: {missing[col]} ({missing[col]/len(self.df)*100:.2f}%)"
                )
        else:
            logger.info("✓ No missing values")
        
        # Check for infinite values
        inf_counts = np.isinf(self.df.select_dtypes(include=[np.number])).sum()
        if inf_counts.any():
            for col in inf_counts[inf_counts > 0].index:
                self.errors.append(
                    f"Infinite values in {col}: {inf_counts[col]}"
                )
        else:
            logger.info("✓ No infinite values")
        
        # Check data types
        non_numeric = []
        for col in self.df.columns:
            if not np.issubdtype(self.df[col].dtype, np.number):
                non_numeric.append(col)
        
        if non_numeric:
            self.errors.append(f"Non-numeric columns: {non_numeric}")
        else:
            logger.info("✓ All features are numeric")
    
    def validate_value_ranges(self):
        """Validate feature value ranges"""
        logger.info("Validating value ranges...")
        
        # Check for negative values in features that should be positive
        positive_features = [
            'SrcBytes', 'DstBytes', 'TotBytes', 'sMeanPktSz', 'dMeanPktSz',
            'Rate', 'SrcRate', 'Load', 'DstPkts'
        ]
        
        for feat in positive_features:
            if feat in self.df.columns:
                negative_count = (self.df[feat] < 0).sum()
                if negative_count > 0:
                    self.warnings.append(
                        f"{feat} has {negative_count} negative values "
                        f"({negative_count/len(self.df)*100:.2f}%)"
                    )
        
        # Check TTL ranges (should be 0-255)
        ttl_features = ['sTtl', 'dTtl']
        for feat in ttl_features:
            if feat in self.df.columns:
                out_of_range = ((self.df[feat] < 0) | (self.df[feat] > 255)).sum()
                if out_of_range > 0:
                    self.errors.append(
                        f"{feat} has {out_of_range} values outside 0-255 range"
                    )
        
        # Check hop count (typically 0-64)
        hop_features = ['sHops', 'dHops']
        for feat in hop_features:
            if feat in self.df.columns:
                unusual = (self.df[feat] > 64).sum()
                if unusual > 0:
                    self.warnings.append(
                        f"{feat} has {unusual} values > 64 (unusual but possible)"
                    )
        
        logger.info("✓ Value range validation complete")
    
    def validate_statistical_properties(self):
        """Validate statistical properties"""
        logger.info("Validating statistical properties...")
        
        # Check for constant features (no variance)
        constant_features = []
        for col in self.df.columns:
            if self.df[col].nunique() == 1:
                constant_features.append(col)
        
        if constant_features:
            self.warnings.append(
                f"Constant features (no variance): {constant_features}. "
                f"These provide no information for the model."
            )
        
        # Check for highly correlated features (may indicate redundancy)
        corr_matrix = self.df.corr()
        high_corr = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                if abs(corr_matrix.iloc[i, j]) > 0.95:
                    high_corr.append((
                        corr_matrix.columns[i],
                        corr_matrix.columns[j],
                        corr_matrix.iloc[i, j]
                    ))
        
        if high_corr:
            self.warnings.append(
                f"Highly correlated feature pairs (|r| > 0.95): {len(high_corr)} pairs found"
            )
            for feat1, feat2, corr in high_corr[:5]:  # Show top 5
                logger.info(f"  {feat1} <-> {feat2}: {corr:.3f}")
        
        logger.info("✓ Statistical validation complete")
    
    def validate_sample_size(self):
        """Validate sample size"""
        logger.info("Validating sample size...")
        
        n_samples = len(self.df)
        n_features = len(self.df.columns)
        
        logger.info(f"  Samples: {n_samples}")
        logger.info(f"  Features: {n_features}")
        
        # Rule of thumb: need at least 10x samples per feature
        min_recommended = n_features * 10
        if n_samples < min_recommended:
            self.warnings.append(
                f"Sample size ({n_samples}) is less than recommended "
                f"({min_recommended} = 10 × {n_features} features). "
                f"Model may overfit."
            )
        else:
            logger.info(f"✓ Adequate sample size (>= 10x features)")
    
    def generate_report(self):
        """Generate validation report"""
        logger.info("\n" + "="*70)
        logger.info("FEATURE VALIDATION REPORT")
        logger.info("="*70)
        
        logger.info(f"\nDataset: {self.features_path}")
        logger.info(f"Samples: {len(self.df)}")
        logger.info(f"Features: {len(self.df.columns)}")
        
        # Summary statistics
        logger.info("\n" + "-"*70)
        logger.info("SUMMARY STATISTICS")
        logger.info("-"*70)
        print(self.df.describe())
        
        # Validation results
        logger.info("\n" + "-"*70)
        logger.info("VALIDATION RESULTS")
        logger.info("-"*70)
        
        if not self.errors and not self.warnings:
            logger.info("✓ ALL VALIDATIONS PASSED!")
            logger.info("  Features are ready for model input.")
            return True
        
        if self.errors:
            logger.error(f"\n❌ ERRORS FOUND: {len(self.errors)}")
            for i, error in enumerate(self.errors, 1):
                logger.error(f"  {i}. {error}")
        
        if self.warnings:
            logger.warning(f"\n⚠ WARNINGS: {len(self.warnings)}")
            for i, warning in enumerate(self.warnings, 1):
                logger.warning(f"  {i}. {warning}")
        
        logger.info("\n" + "="*70)
        
        return len(self.errors) == 0
    
    def run_all_validations(self):
        """Run all validation checks"""
        self.validate_schema()
        self.validate_data_quality()
        self.validate_value_ranges()
        self.validate_statistical_properties()
        self.validate_sample_size()
        
        return self.generate_report()


def main():
    parser = argparse.ArgumentParser(
        description='Validate extracted features against NIDD 5G specification'
    )
    parser.add_argument(
        '--features',
        required=True,
        help='Path to features CSV file'
    )
    parser.add_argument(
        '--strict',
        action='store_true',
        help='Treat warnings as errors'
    )
    
    args = parser.parse_args()
    
    # Run validation
    validator = FeatureValidator(args.features)
    passed = validator.run_all_validations()
    
    # Exit with appropriate code
    if not passed:
        logger.error("\n❌ Validation FAILED")
        exit(1)
    elif args.strict and validator.warnings:
        logger.error("\n❌ Validation FAILED (strict mode, warnings present)")
        exit(1)
    else:
        logger.info("\n✓ Validation PASSED")
        exit(0)


if __name__ == '__main__':
    main()
