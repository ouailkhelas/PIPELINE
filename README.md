# PCAP IDS Feature Extractor

A complete containerized solution for extracting network traffic features from PCAP files using CICFlowMeter and mapping them to NIDD 5G IDS model features.

## Overview

This project provides an end-to-end pipeline for:
1. Processing PCAP files with CICFlowMeter
2. Extracting and mapping 87 CICFlowMeter features to 20 NIDD 5G features
3. Running IDS model predictions on network traffic

### Supported Features (NIDD 5G)

The system extracts these 20 critical features for IDS:

| Feature | Importance | Description |
|---------|-----------|-------------|
| SrcTCPBase | 0.1011 | Source TCP baseline characteristics |
| sTtl | 0.0841 | Source Time To Live |
| sMeanPktSz | 0.0811 | Source mean packet size |
| SrcBytes | 0.0792 | Source total bytes |
| TotBytes | 0.0782 | Total bytes in flow |
| sHops | 0.0587 | Source hops (derived from TTL) |
| AckDat | 0.0509 | ACK with data flags |
| Rate | 0.0449 | Flow byte rate |
| TcpRtt | 0.0437 | TCP Round Trip Time |
| SrcWin | 0.0402 | Source window size |
| DstBytes | 0.0340 | Destination total bytes |
| dMeanPktSz | 0.0318 | Destination mean packet size |
| dHops | 0.0314 | Destination hops |
| DstTCPBase | 0.0235 | Destination TCP baseline |
| SynAck | 0.0230 | SYN and ACK flag counts |
| dTtl | 0.0211 | Destination Time To Live |
| DstWin | 0.0197 | Destination window size |
| Load | 0.0150 | Average bytes per packet |
| DstPkts | 0.0149 | Destination packet count |
| SrcRate | 0.0149 | Source packet rate |

## Project Structure

```
pcap-ids-feature-extractor/
├── docker/
│   └── Dockerfile              # Container definition
├── docker-compose.yml          # Container orchestration
├── scripts/
│   ├── extract_features.py     # Feature extraction & mapping
│   ├── predict.py              # IDS model prediction
│   ├── train_model.py          # Model training (example)
│   ├── run_cicflowmeter.sh     # CICFlowMeter wrapper
│   └── pipeline.sh             # End-to-end pipeline
├── config/
│   └── feature_mapping.yaml    # Feature mapping configuration
├── data/
│   ├── pcap/                   # Input PCAP files
│   └── output/                 # Extracted features & predictions
└── models/
    └── ids_model.pkl           # Trained IDS model (optional)
```

## Quick Start

### 1. Build the Container

```bash
cd pcap-ids-feature-extractor
docker-compose build
```

### 2. Start the Container

```bash
sudo docker compose up -d
```

### 3. Run the Pipeline

```bash
# Copy your PCAP file to data/pcap/
cp your_traffic.pcap data/pcap/

# Execute the pipeline
sudo docker compose exec pcap-ids-extractor bash /app/scripts/pipeline.sh /app/data/pcap/your_traffic.pcap analysis_1
```

### 4. View Results

```bash
# Check extracted features
cat data/output/analysis_1/ids_features.csv

# View predictions (if model exists)
cat data/output/analysis_1/predictions.csv
```

## Detailed Usage

### Step-by-Step Manual Execution

#### Step 1: Run CICFlowMeter

```bash
sudo docker compose exec pcap-ids-extractor bash /app/scripts/run_cicflowmeter.sh \
    /app/data/pcap/traffic.pcap \
    /app/data/output/cic_output
```

This generates a CSV file with 87 CICFlowMeter features.

#### Step 2: Extract IDS Features

```bash
sudo docker compose exec pcap-ids-extractor python3 /app/scripts/extract_features.py \
    --cic-csv /app/data/output/cic_output/*.csv \
    --config /app/config/feature_mapping.yaml \
    --output /app/data/output/ids_features.csv \
    --format csv
```

This maps CICFlowMeter features to your 20 NIDD 5G features.

#### Step 3: Run Predictions (Optional)

```bash
docker-compose exec pcap-ids-extractor python3 /app/scripts/predict.py \
    --features /app/data/output/ids_features.csv \
    --model /app/models/ids_model.pkl \
    --output /app/data/output/predictions.csv \
    --report
```

## Feature Mapping Details

The system uses intelligent mapping strategies:

### Direct Mapping
```yaml
sTtl:
  cic_features: ["min_ttl"]
  computation: "direct"
```

### Computed Features
```yaml
sHops:
  cic_features: ["min_ttl"]
  computation: "hops_from_ttl"
  max_ttl: 64
```

### Aggregated Features
```yaml
TotBytes:
  cic_features: ["Total_Length_of_Fwd_Packets", "Total_Length_of_Bwd_Packets"]
  computation: "sum"
```

### Weighted Combinations
```yaml
AckDat:
  cic_features: ["ACK_Flag_Count", "Fwd_PSH_Flags"]
  computation: "weighted_sum"
  weights: [0.7, 0.3]
```

## Training Your Own Model

### Prepare Training Data

1. Extract features from labeled PCAP files
2. Create a labels CSV with attack/normal classifications

### Train Model

```bash
docker-compose exec pcap-ids-extractor python3 /app/scripts/train_model.py \
    --features /app/data/output/training_features.csv \
    --labels label_column_name \
    --output /app/models/ids_model.pkl \
    --model-type rf
```

Model types:
- `rf`: Random Forest (default)
- `gb`: Gradient Boosting

### Use Your Model

Place the trained model at `models/ids_model.pkl` and it will be automatically used by the pipeline.

## Configuration

### Customize Feature Mapping

Edit `config/feature_mapping.yaml` to:
- Add new feature mappings
- Adjust computation methods
- Change default values
- Modify weights for aggregated features

Example:
```yaml
CustomFeature:
  cic_features: ["Feature1", "Feature2"]
  computation: "weighted_sum"
  weights: [0.6, 0.4]
  description: "My custom feature"
```

### Supported Computation Methods

1. **direct**: Use CICFlowMeter feature as-is
2. **sum**: Add multiple features
3. **multiply**: Multiply features together
4. **weighted_sum**: Weighted combination
5. **ratio**: Divide one feature by another
6. **hops_from_ttl**: Calculate network hops from TTL

## Advanced Usage

### Batch Processing

```bash
# Process multiple PCAP files
for pcap in data/pcap/*.pcap; do
    name=$(basename "$pcap" .pcap)
    docker-compose exec pcap-ids-extractor bash /app/scripts/pipeline.sh \
        "/app/data/pcap/$(basename $pcap)" \
        "$name"
done
```

### Feature Normalization

```bash
docker-compose exec pcap-ids-extractor python3 /app/scripts/extract_features.py \
    --cic-csv /app/data/output/cic_output/*.csv \
    --output /app/data/output/ids_features_normalized.csv \
    --normalize
```

This creates a StandardScaler and saves it as `ids_features_normalized_scaler.pkl`.

### Export to Different Formats

```bash
# JSON format
docker-compose exec pcap-ids-extractor python3 /app/scripts/extract_features.py \
    --cic-csv /app/data/output/cic_output/*.csv \
    --output /app/data/output/features.json \
    --format json

# Parquet format (efficient for large datasets)
docker-compose exec pcap-ids-extractor python3 /app/scripts/extract_features.py \
    --cic-csv /app/data/output/cic_output/*.csv \
    --output /app/data/output/features.parquet \
    --format parquet
```

## Troubleshooting

### CICFlowMeter Not Generating Output

Check Java memory allocation:
```bash
# Increase memory in docker-compose.yml
environment:
  - JAVA_OPTS=-Xmx8g  # Increase from 4g to 8g
```

### Missing Features in CICFlowMeter Output

Some PCAP files may not contain all network protocols. The system uses default values for missing features (configured in `feature_mapping.yaml`).

### Container Performance

For large PCAP files (>1GB):
- Increase container memory limits
- Process files in smaller chunks
- Use batch processing

### Permission Issues

```bash
# Fix permissions on output directory
chmod -R 777 data/output/
```

## Performance Metrics

Typical processing times (on 4-core CPU, 8GB RAM):

| PCAP Size | Flows | Processing Time |
|-----------|-------|-----------------|
| 10 MB | ~5K | ~30 seconds |
| 100 MB | ~50K | ~3 minutes |
| 1 GB | ~500K | ~25 minutes |
| 10 GB | ~5M | ~4 hours |

## Integration with Existing Systems

### Python Integration

```python
import pandas as pd
from extract_features import FeatureExtractor

# Initialize extractor
extractor = FeatureExtractor('config/feature_mapping.yaml')

# Load CICFlowMeter output
cic_df = pd.read_csv('cic_output.csv')

# Extract features
ids_features = extractor.extract_features(cic_df)

# Use features with your model
predictions = your_model.predict(ids_features)
```

### REST API Wrapper (Example)

Create a simple API endpoint:

```python
from flask import Flask, request, jsonify
import subprocess

app = Flask(__name__)

@app.route('/analyze', methods=['POST'])
def analyze_pcap():
    pcap_file = request.files['pcap']
    pcap_file.save('/app/data/pcap/upload.pcap')
    
    # Run pipeline
    result = subprocess.run([
        'bash', '/app/scripts/pipeline.sh',
        '/app/data/pcap/upload.pcap',
        'api_analysis'
    ], capture_output=True)
    
    # Return results
    features = pd.read_csv('/app/data/output/api_analysis/ids_features.csv')
    return jsonify(features.to_dict('records'))
```

## License

MIT License - Feel free to use and modify for your research or production systems.

## Citation

If you use this system in your research, please cite:

```
PCAP IDS Feature Extractor
https://github.com/your-repo/pcap-ids-feature-extractor
```


## Changelog

### Version 1.0.0
- Initial release
- Support for 20 NIDD 5G features
- CICFlowMeter integration
- Docker containerization
- Model prediction pipeline
