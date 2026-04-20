#!/bin/bash
#
# Example Usage Script
# Demonstrates common workflows
#

set -e

echo "========================================="
echo "PCAP IDS Feature Extractor - Examples"
echo "========================================="
echo ""

# Example 1: Basic Pipeline
echo "Example 1: Basic Feature Extraction"
echo "-----------------------------------"
echo "docker-compose exec pcap-ids-extractor bash /app/scripts/pipeline.sh \\"
echo "    /app/data/pcap/traffic.pcap analysis_1"
echo ""

# Example 2: Manual Step-by-Step
echo "Example 2: Manual Step-by-Step Processing"
echo "-----------------------------------------"
echo "# Step 1: Run CICFlowMeter"
echo "docker-compose exec pcap-ids-extractor bash /app/scripts/run_cicflowmeter.sh \\"
echo "    /app/data/pcap/traffic.pcap /app/data/output/cic_raw"
echo ""
echo "# Step 2: Extract Features"
echo "docker-compose exec pcap-ids-extractor python3 /app/scripts/extract_features.py \\"
echo "    --cic-csv /app/data/output/cic_raw/*.csv \\"
echo "    --output /app/data/output/features.csv"
echo ""
echo "# Step 3: Run Predictions"
echo "docker-compose exec pcap-ids-extractor python3 /app/scripts/predict.py \\"
echo "    --features /app/data/output/features.csv \\"
echo "    --model /app/models/ids_model.pkl \\"
echo "    --output /app/data/output/predictions.csv \\"
echo "    --report"
echo ""

# Example 3: Batch Processing
echo "Example 3: Batch Processing Multiple PCAPs"
echo "------------------------------------------"
cat << 'EOF'
for pcap in data/pcap/*.pcap; do
    name=$(basename "$pcap" .pcap)
    echo "Processing: $name"
    docker-compose exec pcap-ids-extractor bash /app/scripts/pipeline.sh \
        "/app/data/pcap/$(basename $pcap)" "$name"
done
EOF
echo ""

# Example 4: Training a Model
echo "Example 4: Train Your Own IDS Model"
echo "-----------------------------------"
echo "# Assuming you have labeled training data"
echo "docker-compose exec pcap-ids-extractor python3 /app/scripts/train_model.py \\"
echo "    --features /app/data/output/training_features.csv \\"
echo "    --labels attack_label \\"
echo "    --output /app/models/my_model.pkl \\"
echo "    --model-type rf"
echo ""

# Example 5: Feature Normalization
echo "Example 5: Extract Normalized Features"
echo "--------------------------------------"
echo "docker-compose exec pcap-ids-extractor python3 /app/scripts/extract_features.py \\"
echo "    --cic-csv /app/data/output/cic_raw/*.csv \\"
echo "    --output /app/data/output/features_normalized.csv \\"
echo "    --normalize"
echo ""

# Example 6: Different Output Formats
echo "Example 6: Export to Different Formats"
echo "--------------------------------------"
echo "# JSON format"
echo "docker-compose exec pcap-ids-extractor python3 /app/scripts/extract_features.py \\"
echo "    --cic-csv /app/data/output/cic_raw/*.csv \\"
echo "    --output /app/data/output/features.json \\"
echo "    --format json"
echo ""
echo "# Parquet format (efficient for big data)"
echo "docker-compose exec pcap-ids-extractor python3 /app/scripts/extract_features.py \\"
echo "    --cic-csv /app/data/output/cic_raw/*.csv \\"
echo "    --output /app/data/output/features.parquet \\"
echo "    --format parquet"
echo ""

# Example 7: Interactive Container Access
echo "Example 7: Interactive Container Shell"
echo "--------------------------------------"
echo "docker-compose exec pcap-ids-extractor /bin/bash"
echo ""

# Example 8: View Logs
echo "Example 8: View Container Logs"
echo "------------------------------"
echo "docker-compose logs -f pcap-ids-extractor"
echo ""

echo "========================================="
echo "Quick Start"
echo "========================================="
echo ""
echo "1. Build the container:"
echo "   docker-compose build"
echo ""
echo "2. Start the container:"
echo "   docker-compose up -d"
echo ""
echo "3. Copy your PCAP file:"
echo "   cp your_traffic.pcap data/pcap/"
echo ""
echo "4. Run the pipeline:"
echo "   docker-compose exec pcap-ids-extractor bash /app/scripts/pipeline.sh \\"
echo "       /app/data/pcap/your_traffic.pcap my_analysis"
echo ""
echo "5. View results:"
echo "   ls -lh data/output/my_analysis/"
echo "   head data/output/my_analysis/ids_features.csv"
echo ""
