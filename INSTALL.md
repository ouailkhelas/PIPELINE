# Quick Installation Guide

## 5-Minute Setup

### Prerequisites
- Docker (20.10+)
- Docker Compose (1.29+)
- 8GB RAM minimum
- 20GB free disk space

### Installation

```bash
# 1. Navigate to project directory
cd pcap-ids-feature-extractor

# 2. Build container (takes 5-10 minutes)
make build
# OR: docker-compose build

# 3. Start container
make start
# OR: docker-compose up -d

# 4. Run tests
make test
# OR: docker-compose exec pcap-ids-extractor bash /app/scripts/test_system.sh
```

### First Use

```bash
# 1. Copy your PCAP file
cp your_traffic.pcap data/pcap/

# 2. Process it
make process PCAP=your_traffic.pcap NAME=test1
# OR: docker-compose exec pcap-ids-extractor \
#     bash /app/scripts/pipeline.sh \
#     /app/data/pcap/your_traffic.pcap test1

# 3. View results
cat data/output/test1/ids_features.csv
```

### Verify Output

Your output should have:
- **Exactly 20 columns** (features)
- **Column names**: SrcTCPBase, sTtl, sMeanPktSz, SrcBytes, TotBytes, sHops, AckDat, Rate, TcpRtt, SrcWin, DstBytes, dMeanPktSz, dHops, DstTCPBase, SynAck, dTtl, DstWin, Load, DstPkts, SrcRate
- **Numeric values** only
- **No missing values** (NaN)

### Validate Features

```bash
docker-compose exec pcap-ids-extractor python3 /app/scripts/validate_features.py \
    --features /app/data/output/test1/ids_features.csv
```

## Common Commands

```bash
# Process multiple files
make batch

# Access container shell
make shell

# View logs
make logs

# Stop container
make stop

# See all commands
make help
```

## Adding Your Model

```bash
# 1. Copy your trained model
cp your_model.pkl models/ids_model.pkl

# 2. Process PCAP (predictions run automatically)
make process PCAP=traffic.pcap NAME=analysis1

# 3. Check predictions
cat data/output/analysis1/predictions.csv
```

## Troubleshooting

### Container won't build
```bash
# Check Docker
docker --version
docker-compose --version

# Clean and rebuild
docker-compose down
docker system prune -f
make build
```

### Out of memory
```bash
# Edit docker-compose.yml
# Change: JAVA_OPTS=-Xmx4g
# To:     JAVA_OPTS=-Xmx8g
make restart
```

### Tests fail
```bash
# Check logs
make logs

# Try manual test
make shell
bash /app/scripts/test_system.sh
```

## What's Next?

1. **Process your PCAPs**: Use `make process` or `make batch`
2. **Validate features**: Use `validate_features.py`
3. **Integrate model**: Copy to `models/ids_model.pkl`
4. **Customize mapping**: Edit `config/feature_mapping.yaml`
5. **Read documentation**: See `README.md` for details

## Support

- **Full Documentation**: README.md
- **Examples**: EXAMPLES.sh
- **Project Summary**: PROJECT_SUMMARY.md
- **Deployment Checklist**: DEPLOYMENT_CHECKLIST.md

## Quick Reference

| Task | Command |
|------|---------|
| Build | `make build` |
| Start | `make start` |
| Test | `make test` |
| Process file | `make process PCAP=file.pcap NAME=out1` |
| Batch process | `make batch` |
| Shell access | `make shell` |
| View logs | `make logs` |
| Stop | `make stop` |
| Clean outputs | `make clean` |

---

**Ready to go?** Run `make quickstart` to build, start, and test everything at once!
