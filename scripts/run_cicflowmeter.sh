#!/bin/bash
#
# Run CICFlowMeter on PCAP files
#

set -e

PCAP_FILE="$1"
OUTPUT_DIR="$2"

if [ -z "$PCAP_FILE" ] || [ -z "$OUTPUT_DIR" ]; then
    echo "Usage: $0 <pcap_file> <output_dir>"
    exit 1
fi

if [ ! -f "$PCAP_FILE" ]; then
    echo "Error: PCAP file not found: $PCAP_FILE"
    exit 1
fi

mkdir -p "$OUTPUT_DIR"

echo "=== Running CICFlowMeter ==="
echo "Input PCAP: $PCAP_FILE"
echo "Output Dir: $OUTPUT_DIR"

# Run CICFlowMeter
cd /opt/CICFlowMeter
./gradlew exeCMD -PcmdArgs="$PCAP_FILE $OUTPUT_DIR"

echo "=== CICFlowMeter Complete ==="

# Find generated CSV file
CSV_FILE=$(find "$OUTPUT_DIR" -name "*.csv" | head -n 1)

if [ -z "$CSV_FILE" ]; then
    echo "Error: No CSV output found"
    exit 1
fi

echo "Generated CSV: $CSV_FILE"
echo "$CSV_FILE"
