# EGROF: Explainable Green Resource Optimization Framework for Sustainable AWS Cloud

An explainable, ML-driven, multi-objective framework that recommends resource-efficient AWS EC2 configurations. EGROF predicts response time from real telemetry, estimates cost, energy and carbon with documented formulas, ranks feasible configurations with a composite **Green Cloud Health Score (GCHS)** under a performance floor, and explains the underlying model with **SHAP**.

> **Paper:** *EGROF: An Explainable Green Resource Optimization Framework for Sustainable AWS Cloud*, Swagata Sinha, Sandeep Kumar, Gaurav Raj (Sharda University). Presented at the International Conference on AI & Emerging Technology 3.0, Global AI Summit 2026 (Paper ID 2675).

![Architecture](results/figures/paper_page3_architecture.png)

## Pipeline
1. **Ingestion and preprocessing**: load telemetry (S3 or Bitbrains), clean, de-duplicate, time-aware split, lag features (t-1, t-2, t-3, t-6)
2. **Prediction**: Random Forest, XGBoost, Decision Tree, Linear Regression (MAE, RMSE, R²)
3. **Estimation**: cost, energy, carbon (estimates only)
   - `P_avg = P_min + (P_max - P_min) * u/100`, with P_min = 0.74 W and P_max = 3.5 W per vCPU
   - `E = P_avg * vCPUs * hours * PUE / 1000`, with PUE = 1.135
   - `C = E * EF`, with EF = 0.379 kgCO2e/kWh (EPA eGRID, US-East-1); `Cost = price * n * hours`
4. **GCHS scoring**: min-max sub-scores (cost, energy, carbon, performance), weights 0.25 each
5. **Constrained optimization**: keep configs with throughput ≥ 0.85 × best, then argmax GCHS
6. **Explainability**: SHAP TreeExplainer, global (mean |SHAP|) and local per-record

AWS (EC2, CloudWatch, Lambda, S3) is infrastructure only; all analytics run in Colab.

## Headline results (preliminary)
| | Result |
|---|---|
| Bitbrains (300k held-out) | RF R² = 0.927, XGBoost R² = 0.926 |
| AWS pilot (n = 15 held-out) | RF R² = 0.9095, XGBoost 0.8548, DT 0.7716, LR -0.0627 |
| Recommendation | t3.small (GCHS 75 vs 70): energy/carbon -8.44%, response time -17.63%, throughput -10.14%, cost +88.14% |
| Top SHAP feature | cpu_utilization_percent (mean abs SHAP 113.79 ms) |

Full tables: [`results/RESULTS.md`](results/RESULTS.md). Energy and carbon are modeled, not metered; the pilot is small (72 records). See limitations there.

## Repository layout
```
notebooks/      01_Environment_Setup, 02_Bitbrains_ML_Pipeline, 03_AWS_Pilot_Pipeline (Colab)
data/aws_pilot/ 72-record EC2/CloudWatch master table, SHAP outputs, AWS carbon tool export
literature/     LITERATURE_REVIEW.md + source spreadsheets (38-paper table, 30 relevant papers, gaps)
results/        RESULTS.md and figure pages
paper/          Research paper (PDF)
docs/           PBL-3 report, project summary, HLD/LLD, AWS implementation notes
presentation/   Proposal deck and Global AI Summit 2026 slides
```

## Reproducing
```bash
pip install -r requirements.txt
```
- **Bitbrains:** notebook `02` downloads GWA-T-12 fastStorage via Kaggle (`gauravdhamane/gwa-bitbrains`). Raw traces are not stored in this repo.
- **AWS pilot:** notebook `03` reads `data/aws_pilot/egrof_master_final.csv` (or pulls from S3 via boto3 with your own credentials; no keys are committed).
- Open notebooks in Google Colab or Jupyter.

## Data notes
- Bitbrains GWA-T-12: public, TU Delft Grid Workloads Archive (Shen, van Beek, Iosup, CCGrid 2015).
- `aws_carbon_footprint_export.csv` is an account-level export from the AWS Customer Carbon Footprint Tool, used only as a sanity check. The AWS account ID column has been anonymized.

## Base paper
Karim et al., *BHyPreC*, IEEE Access, 2021.

## License
MIT. See [LICENSE](LICENSE).

## Author
Swagata Sinha, B.Tech CSE, Sharda University. Mentor: Dr. Sandeep Kumar Sir and Gaurav Raj Sir
