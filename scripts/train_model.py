#!/usr/bin/env python3
"""
Example IDS Model Training Script
Train a model on extracted features
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import joblib
import argparse
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def train_ids_model(features_path, labels_path, output_path, model_type='rf'):
    """
    Train IDS model on extracted features
    
    Args:
        features_path: Path to features CSV
        labels_path: Path to labels CSV (or column name in features)
        output_path: Path to save trained model
        model_type: 'rf' for Random Forest, 'gb' for Gradient Boosting
    """
    logger.info("Loading training data...")
    features_df = pd.read_csv(features_path)
    
    # Load labels
    if labels_path.endswith('.csv'):
        labels_df = pd.read_csv(labels_path)
        y = labels_df['label'].values
    elif labels_path in features_df.columns:
        y = features_df[labels_path].values
        features_df = features_df.drop(columns=[labels_path])
    else:
        raise ValueError(f"Labels not found: {labels_path}")
    
    X = features_df.values
    feature_names = features_df.columns.tolist()
    
    logger.info(f"Dataset: {X.shape[0]} samples, {X.shape[1]} features")
    logger.info(f"Class distribution: {np.bincount(y.astype(int))}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    logger.info(f"Training set: {X_train.shape[0]} samples")
    logger.info(f"Test set: {X_test.shape[0]} samples")
    
    # Train model
    logger.info(f"Training {model_type.upper()} model...")
    
    if model_type == 'rf':
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=20,
            min_samples_split=10,
            min_samples_leaf=4,
            random_state=42,
            n_jobs=-1
        )
    elif model_type == 'gb':
        model = GradientBoostingClassifier(
            n_estimators=100,
            max_depth=10,
            learning_rate=0.1,
            random_state=42
        )
    else:
        raise ValueError(f"Unknown model type: {model_type}")
    
    model.fit(X_train, y_train)
    
    # Evaluate
    logger.info("\nTraining Evaluation:")
    train_score = model.score(X_train, y_train)
    logger.info(f"Training Accuracy: {train_score:.4f}")
    
    logger.info("\nTest Evaluation:")
    test_score = model.score(X_test, y_test)
    logger.info(f"Test Accuracy: {test_score:.4f}")
    
    y_pred = model.predict(X_test)
    
    logger.info("\nClassification Report:")
    print(classification_report(y_test, y_pred, 
                                target_names=['Normal', 'Attack']))
    
    logger.info("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    # Feature importance
    if hasattr(model, 'feature_importances_'):
        logger.info("\nTop 10 Feature Importances:")
        importances = model.feature_importances_
        indices = np.argsort(importances)[::-1][:10]
        
        for i, idx in enumerate(indices, 1):
            logger.info(f"{i:2d}. {feature_names[idx]:30s} importance={importances[idx]:.4f}")
    
    # Cross-validation
    logger.info("\n5-Fold Cross-Validation:")
    cv_scores = cross_val_score(model, X, y, cv=5, n_jobs=-1)
    logger.info(f"CV Scores: {cv_scores}")
    logger.info(f"Mean CV Score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
    
    # Save model
    logger.info(f"\nSaving model to {output_path}")
    joblib.dump(model, output_path)
    logger.info("Model saved successfully!")
    
    # Save feature names
    feature_info_path = output_path.replace('.pkl', '_features.txt')
    with open(feature_info_path, 'w') as f:
        f.write('\n'.join(feature_names))
    logger.info(f"Feature names saved to {feature_info_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Train IDS model on extracted features'
    )
    parser.add_argument(
        '--features',
        required=True,
        help='Path to features CSV file'
    )
    parser.add_argument(
        '--labels',
        required=True,
        help='Path to labels CSV or column name in features'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Path to save trained model'
    )
    parser.add_argument(
        '--model-type',
        choices=['rf', 'gb'],
        default='rf',
        help='Model type: rf=Random Forest, gb=Gradient Boosting'
    )
    
    args = parser.parse_args()
    
    train_ids_model(
        args.features,
        args.labels,
        args.output,
        args.model_type
    )


if __name__ == '__main__':
    main()
