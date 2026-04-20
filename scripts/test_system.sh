#!/bin/bash
#
# Integration Test Script
# Tests the entire pipeline with sample data
#

set -e

echo "========================================="
echo "PCAP IDS Feature Extractor - Test Suite"
echo "========================================="
echo ""

TEST_DIR="/app/data/test"
mkdir -p "$TEST_DIR"

# Test 1: Feature Mapping Configuration
echo "[Test 1/5] Validating Feature Mapping Configuration..."
python3 -c "
import yaml
with open('/app/config/feature_mapping.yaml', 'r') as f:
    config = yaml.safe_load(f)
    
expected_features = [
    'SrcTCPBase', 'sTtl', 'sMeanPktSz', 'SrcBytes', 'TotBytes',
    'sHops', 'AckDat', 'Rate', 'TcpRtt', 'SrcWin',
    'DstBytes', 'dMeanPktSz', 'dHops', 'DstTCPBase', 'SynAck',
    'dTtl', 'DstWin', 'Load', 'DstPkts', 'SrcRate'
]

missing = set(expected_features) - set(config['feature_mapping'].keys())
if missing:
    print(f'ERROR: Missing features in config: {missing}')
    exit(1)
    
print(f'✓ All {len(expected_features)} features configured correctly')
"
echo ""

# Test 2: Python Dependencies
echo "[Test 2/5] Checking Python Dependencies..."
python3 -c "
import pandas
import numpy
import sklearn
import yaml
import joblib
print('✓ All Python dependencies available')
"
echo ""

# Test 3: Script Permissions
echo "[Test 3/5] Checking Script Permissions..."
SCRIPTS=(
    "/app/scripts/run_cicflowmeter.sh"
    "/app/scripts/pipeline.sh"
    "/app/scripts/extract_features.py"
    "/app/scripts/predict.py"
    "/app/scripts/train_model.py"
)

for script in "${SCRIPTS[@]}"; do
    if [ ! -x "$script" ]; then
        echo "ERROR: $script is not executable"
        exit 1
    fi
done
echo "✓ All scripts are executable"
echo ""

# Test 4: Feature Extraction Logic
echo "[Test 4/5] Testing Feature Extraction Logic..."
python3 << 'EOF'
import sys
import pandas as pd
import numpy as np
sys.path.insert(0, '/app/scripts')

from extract_features import FeatureExtractor

# Create sample CICFlowMeter-like data
sample_data = {
    'min_ttl': [64, 128, 255],
    'max_ttl': [64, 128, 255],
    'Fwd_Packet_Length_Mean': [100, 200, 300],
    'Bwd_Packet_Length_Mean': [80, 160, 240],
    'Total_Fwd_Packets': [10, 20, 30],
    'Total_Backward_Packets': [5, 10, 15],
    'Total_Length_of_Fwd_Packets': [1000, 4000, 9000],
    'Total_Length_of_Bwd_Packets': [400, 1600, 3600],
    'Init_Win_bytes_forward': [8192, 16384, 32768],
    'Init_Win_bytes_backward': [4096, 8192, 16384],
    'Flow_Bytes/s': [1000, 2000, 3000],
    'Fwd_Packets/s': [10, 20, 30],
    'Flow_IAT_Mean': [100, 200, 300],
    'SYN_Flag_Count': [1, 2, 3],
    'ACK_Flag_Count': [5, 10, 15],
    'Fwd_PSH_Flags': [2, 4, 6],
    'Bwd_PSH_Flags': [1, 2, 3],
    'Fwd_URG_Flags': [0, 0, 0],
    'Bwd_URG_Flags': [0, 0, 0],
}

df = pd.DataFrame(sample_data)

# Initialize extractor
extractor = FeatureExtractor('/app/config/feature_mapping.yaml')

# Extract features
result = extractor.extract_features(df)

# Verify output
expected_features = 20
if len(result.columns) != expected_features:
    print(f'ERROR: Expected {expected_features} features, got {len(result.columns)}')
    sys.exit(1)

if len(result) != len(df):
    print(f'ERROR: Expected {len(df)} rows, got {len(result)}')
    sys.exit(1)

print(f'✓ Feature extraction working correctly')
print(f'  Input: {len(df)} flows with {len(df.columns)} CIC features')
print(f'  Output: {len(result)} flows with {len(result.columns)} IDS features')
EOF
echo ""

# Test 5: Directory Structure
echo "[Test 5/5] Verifying Directory Structure..."
DIRS=(
    "/app/data/pcap"
    "/app/data/output"
    "/app/models"
    "/app/config"
    "/app/scripts"
)

for dir in "${DIRS[@]}"; do
    if [ ! -d "$dir" ]; then
        echo "ERROR: Directory not found: $dir"
        exit 1
    fi
done
echo "✓ All required directories exist"
echo ""

echo "========================================="
echo "All Tests Passed! ✓"
echo "========================================="
echo ""
echo "System is ready to process PCAP files."
echo ""
echo "Quick Start:"
echo "  1. Place PCAP files in: /app/data/pcap/"
echo "  2. Run: bash /app/scripts/pipeline.sh <pcap_file> <output_name>"
echo "  3. View results in: /app/data/output/<output_name>/"
echo ""
