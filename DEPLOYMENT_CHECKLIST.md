# Deployment Checklist

## Pre-Deployment

- [ ] Docker installed (version 20.10+)
- [ ] Docker Compose installed (version 1.29+)
- [ ] At least 8GB RAM available
- [ ] At least 20GB disk space
- [ ] PCAP files ready for testing

## Build & Setup

- [ ] Navigate to project directory: `cd pcap-ids-feature-extractor`
- [ ] Build container: `docker-compose build`
- [ ] Verify build: `docker-compose images`
- [ ] Start container: `docker-compose up -d`
- [ ] Check status: `docker-compose ps`

## Initial Testing

- [ ] Run integration tests: `docker-compose exec pcap-ids-extractor bash /app/scripts/test_system.sh`
- [ ] All tests pass
- [ ] Copy sample PCAP to `data/pcap/`
- [ ] Run pipeline on sample: `docker-compose exec pcap-ids-extractor bash /app/scripts/pipeline.sh /app/data/pcap/sample.pcap test1`
- [ ] Check output: `ls -lh data/output/test1/`
- [ ] Verify features: `head data/output/test1/ids_features.csv`

## Feature Validation

- [ ] Features file contains 20 columns (your NIDD 5G features)
- [ ] Column names match exactly:
  - SrcTCPBase, sTtl, sMeanPktSz, SrcBytes, TotBytes
  - sHops, AckDat, Rate, TcpRtt, SrcWin
  - DstBytes, dMeanPktSz, dHops, DstTCPBase, SynAck
  - dTtl, DstWin, Load, DstPkts, SrcRate
- [ ] No missing values (NaN)
- [ ] Values are numeric
- [ ] Row count matches expected flow count

## Model Integration (Optional)

- [ ] Place trained model at `models/ids_model.pkl`
- [ ] Model expects 20 features in correct order
- [ ] Test prediction: `docker-compose exec pcap-ids-extractor python3 /app/scripts/predict.py --features /app/data/output/test1/ids_features.csv --model /app/models/ids_model.pkl --output /app/data/output/test1/predictions.csv --report`
- [ ] Predictions file created
- [ ] Classification distribution looks correct

## Customization (If Needed)

- [ ] Review `config/feature_mapping.yaml`
- [ ] Adjust weights if needed
- [ ] Test with modified config
- [ ] Compare output with original

## Production Readiness

- [ ] Set resource limits in `docker-compose.yml`
- [ ] Configure volume backups for `data/output/`
- [ ] Set up log rotation
- [ ] Document any custom configurations
- [ ] Create backup of working configuration

## Performance Tuning

- [ ] Monitor memory usage: `docker stats pcap-ids-extractor`
- [ ] Adjust Java heap if needed: `-Xmx4g` → `-Xmx8g`
- [ ] Test with large PCAP files (>1GB)
- [ ] Measure processing time
- [ ] Optimize for your workload

## Batch Processing Setup

- [ ] Create batch processing script
- [ ] Test with multiple PCAP files
- [ ] Verify all outputs
- [ ] Set up automation (cron/scheduler if needed)

## Documentation

- [ ] Read README.md completely
- [ ] Review EXAMPLES.sh
- [ ] Understand PROJECT_SUMMARY.md
- [ ] Document any custom changes
- [ ] Train team on usage

## Maintenance

- [ ] Schedule regular updates: `docker-compose pull && docker-compose build`
- [ ] Monitor disk usage in `data/output/`
- [ ] Clean old analysis results periodically
- [ ] Keep logs of processing runs
- [ ] Version control your configurations

## Troubleshooting Checklist

If issues occur:

- [ ] Check container logs: `docker-compose logs -f`
- [ ] Verify PCAP file is valid: `tcpdump -r file.pcap | head`
- [ ] Check disk space: `df -h`
- [ ] Verify permissions: `ls -la data/`
- [ ] Re-run tests: `bash /app/scripts/test_system.sh`
- [ ] Check CICFlowMeter output: `ls data/output/*/cic_output/`
- [ ] Validate feature mapping config: `yamllint config/feature_mapping.yaml`

## Success Criteria

✅ Container builds successfully
✅ All integration tests pass
✅ Sample PCAP processes without errors
✅ Output contains exactly 20 features
✅ Feature names match NIDD 5G specification
✅ No data quality issues (NaN, inf, etc.)
✅ Processing time is acceptable for your use case
✅ Model predictions work (if using model)
✅ Team understands how to use the system
✅ Documentation is clear and complete

## Post-Deployment

- [ ] Monitor first production runs
- [ ] Collect feedback from users
- [ ] Measure actual performance metrics
- [ ] Document lessons learned
- [ ] Plan improvements/optimizations
- [ ] Set up monitoring/alerting if needed

## Notes

Date deployed: __________
Deployed by: __________
Configuration version: __________
Any customizations: __________
Known issues: __________
