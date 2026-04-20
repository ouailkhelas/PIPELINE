#!/bin/bash
#
# End-to-end pipeline: PCAP -> Features -> IDS Prediction
#

set -e

PCAP_FILE="$1"
OUTPUT_NAME="${2:-output}"

if [ -z "$PCAP_FILE" ]; then
    echo "Usage: $0 <pcap_file> [output_name]"
    echo ""
    echo "Example: $0 /app/data/pcap/traffic.pcap my_analysis"
    exit 1
fi

if [ ! -f "$PCAP_FILE" ]; then
    echo "Error: PCAP file not found: $PCAP_FILE"
    exit 1
fi

WORK_DIR="/app/data/output/${OUTPUT_NAME}"
mkdir -p "$WORK_DIR"

echo "========================================="
echo "PCAP to IDS Features Pipeline"
echo "========================================="
echo "PCAP File: $PCAP_FILE"
echo "Output Directory: $WORK_DIR"
echo ""

# Step 1: Run CICFlowMeter
echo "[Step 1/3] Running CICFlowMeter..."
CIC_OUTPUT="${WORK_DIR}/cic_output"
mkdir -p "$CIC_OUTPUT"

bash /app/scripts/run_cicflowmeter.sh "$PCAP_FILE" "$CIC_OUTPUT" > "${WORK_DIR}/cicflowmeter.log" 2>&1

CSV_FILE=$(find "$CIC_OUTPUT" -name "*.csv" | head -n 1)

if [ -z "$CSV_FILE" ]; then
    echo "Error: CICFlowMeter did not generate CSV output"
    cat "${WORK_DIR}/cicflowmeter.log"
    exit 1
fi

echo "✓ CICFlowMeter output: $CSV_FILE"
echo ""

# Step 2: Extract and map features
echo "[Step 2/3] Extracting IDS features..."
FEATURES_FILE="${WORK_DIR}/ids_features.csv"

python3 /app/scripts/extract_features.py \
    --cic-csv "$CSV_FILE" \
    --config /app/config/feature_mapping.yaml \
    --output "$FEATURES_FILE" \
    --format csv

echo "✓ Features extracted: $FEATURES_FILE"
echo ""

# Step 3: Run prediction (if model exists)
echo "[Step 3/3] Checking for IDS model..."
MODEL_FILE="/app/models/ids_model.pkl"

if [ -f "$MODEL_FILE" ]; then
    echo "Model found. Running predictions..."
    PREDICTIONS_FILE="${WORK_DIR}/predictions.csv"
    
    python3 /app/scripts/predict.py \
        --features "$FEATURES_FILE" \
        --model "$MODEL_FILE" \
        --output "$PREDICTIONS_FILE"
    
    echo "✓ Predictions saved: $PREDICTIONS_FILE"
else
    echo "⚠ No model found at $MODEL_FILE"
    echo "  Skipping prediction step"
    echo "  To add a model, mount it to /app/models/ids_model.pkl"
fi

echo ""
echo "========================================="
echo "Pipeline Complete!"
echo "========================================="
echo "Results in: $WORK_DIR"
echo ""
echo "Files:"
echo "  - CICFlowMeter output: $CSV_FILE"
echo "  - IDS features: $FEATURES_FILE"
[ -f "$PREDICTIONS_FILE" ] && echo "  - Predictions: $PREDICTIONS_FILE"
echo ""
echo "Feature count: $(head -n 1 "$FEATURES_FILE" | tr ',' '\n' | wc -l)"
echo "Flow count: $(tail -n +2 "$FEATURES_FILE" | wc -l)"
