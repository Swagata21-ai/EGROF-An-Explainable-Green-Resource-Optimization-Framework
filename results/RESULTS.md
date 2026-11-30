# Results Summary

All figures come from the paper (`paper/EGROF_Research_Paper.pdf`) and the notebooks. Energy and carbon are **modeled estimates, not measurements**. Findings are preliminary.

## Model comparison: AWS pilot (held-out n = 15, target = response_time_ms)
| Model | MAE (ms) | RMSE (ms) | R² | Rank |
|---|---|---|---|---|
| Random Forest | 32.81 | 48.51 | 0.9095 | 1 (selected) |
| XGBoost | 40.02 | 61.46 | 0.8548 | 2 |
| Decision Tree | 43.53 | 77.09 | 0.7716 | 3 |
| Linear Regression | 112.80 | 166.27 | -0.0627 | 4 |

## Bitbrains fastStorage (time-aware split, 1,000,000 train / 300,000 test, target = next CPU usage in MHz)
| Model | MAE | RMSE | R² |
|---|---|---|---|
| Random Forest (100 trees, depth 20) | 199.41 | 1112.30 | 0.927 |
| XGBoost (300 est., depth 8, lr 0.05) | 203.14 | 1123.97 | 0.926 |

MHz and ms errors are on different scales and must not be compared.

## Sustainability estimates and GCHS (AWS pilot)
| Metric | t3.micro | t3.small |
|---|---|---|
| Runtime (h) | 2.2979 | 2.1616 |
| Mean CPU (%) | 7.63 | 5.10 |
| Mean response (ms) | 234.59 | 193.24 |
| Mean throughput (RPS) | 98.49 | 88.50 |
| Energy (kWh) | 0.004388 | 0.004017 |
| Carbon (kgCO2e) | 0.001663 | 0.001523 |
| Cost (USD) | 0.0239 | 0.0450 |
| GCHS | 70 | 75 |

**Recommendation (85% throughput floor = 83.72 RPS):** t3.small. Estimated energy and carbon -8.44%, response time -17.63%, throughput -10.14% (still above the floor), cost +88.14%. A greener, faster option at a premium, not a cost saving. The 5-point GCHS margin is slim and weight-sensitive.

## SHAP (Random Forest, AWS pilot): global mean |SHAP|
See `data/aws_pilot/global_shap.csv`: cpu_utilization_percent 113.79, network_out_bytes 21.07, throughput_rps 20.00, network_in_bytes 8.13, memory_utilization_percent 6.91, disk_utilization_percent 4.57.

## Provider cross-check (AWS Customer Carbon Footprint Tool, 36 monthly records)
Market-based emissions = 25.2% of location-based (0.001715 vs 0.006802 in tool units); 96% of activity in US-East (N. Virginia), matching the assumed eGRID region. Account-level check only.

## Known limitations
Small pilot (72 records, 15 test); throughput is both input and outcome (ablation needed); instance types observed in different time windows; baselines B1-B3 not separable with two candidates; SHAP stability untested; SageMaker retraining not executed.
