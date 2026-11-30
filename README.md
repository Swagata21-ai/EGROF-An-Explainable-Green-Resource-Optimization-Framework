# EGROF: Explainable Green Resource Optimization Framework for Sustainable AWS Cloud

<p align="center">
  <strong>An explainable, machine-learning-driven framework for sustainable AWS cloud resource optimization.</strong>
</p>

EGROF combines workload prediction, resource-performance analysis, estimated energy and carbon consumption, cost evaluation, multi-objective optimization, and explainable AI (XAI) to recommend more sustainable AWS EC2 configurations.

The framework is designed to help cloud operators understand not only **which resource configuration is recommended**, but also **why the recommendation is made**.

> **Research project:** *EGROF: An Explainable Green Resource Optimization Framework for Sustainable AWS Cloud*  
> **Authors:** Swagata Sinha, Sandeep Kumar, Gaurav Raj — Sharda University  
> **Presentation:** International Conference on AI & Emerging Technology 3.0, Global AI Summit 2026  
> **Paper ID:** 2675

---

## Table of Contents

- [1. Introduction](#1-introduction)
- [2. Problem Statement](#2-problem-statement)
- [3. Objectives](#3-objectives)
- [4. Key Features](#4-key-features)
- [5. System Architecture](#5-system-architecture)
- [6. Methodology](#6-methodology)
- [7. Machine Learning Models](#7-machine-learning-models)
- [8. Green Cloud Health Score](#8-green-cloud-health-score)
- [9. Explainable AI with SHAP](#9-explainable-ai-with-shap)
- [10. Experimental Results](#10-experimental-results)
- [11. Repository Structure](#11-repository-structure)
- [12. Installation](#12-installation)
- [13. Running the Project](#13-running-the-project)
- [14. Dataset and Data Sources](#14-dataset-and-data-sources)
- [15. Technology Stack](#15-technology-stack)
- [16. Limitations and Future Work](#16-limitations-and-future-work)
- [17. Research and References](#17-research-and-references)
- [18. License](#18-license)
- [19. Acknowledgements](#19-acknowledgements)

---

## 1. Introduction

Cloud computing provides scalable infrastructure for modern applications, but selecting and operating cloud resources involves trade-offs among performance, cost, energy consumption, and carbon emissions.

Traditional resource-selection approaches often prioritize performance or cost. Sustainability-aware approaches add energy and carbon considerations, but their recommendations can be difficult to interpret.

**EGROF addresses this challenge through an integrated and explainable optimization workflow.** It uses machine learning to predict workload performance, estimates the sustainability and financial impact of candidate AWS EC2 configurations, applies a performance constraint, and uses SHAP to explain model behaviour.

The project includes two experimental tracks:

1. **Bitbrains workload experiment:** evaluates workload prediction using the GWA-T-12 fastStorage trace.
2. **AWS pilot experiment:** evaluates the framework using a small EC2/CloudWatch-based dataset and compares candidate instance configurations.

## 2. Problem Statement

Cloud resource selection is a multi-objective problem. A configuration that reduces cost may not provide the desired response time, while a faster configuration may consume more resources or cost more.

A practical decision-support framework should therefore:

- Predict workload or response-time behaviour from telemetry.
- Compare candidate resource configurations.
- Consider performance, cost, energy, and carbon together.
- Respect a minimum performance requirement.
- Explain the factors influencing predictions and recommendations.

EGROF brings these activities together in one workflow.

## 3. Objectives

- Build machine-learning models for workload and response-time prediction.
- Evaluate multiple regression algorithms using standard performance metrics.
- Estimate EC2-related cost, energy consumption, and carbon emissions.
- Develop a composite Green Cloud Health Score (GCHS).
- Recommend a configuration subject to a performance constraint.
- Apply SHAP to provide global and record-level explanations.
- Explore the use of AWS services for cloud telemetry and data handling.

## 4. Key Features

| Feature | Description |
|---|---|
| Workload prediction | Uses historical telemetry and lag-based features to predict workload behaviour. |
| Model comparison | Evaluates Random Forest, XGBoost, Decision Tree, and Linear Regression where implemented. |
| Sustainability estimation | Estimates energy use and carbon emissions using documented formulas and assumptions. |
| Cost estimation | Estimates infrastructure cost using instance pricing inputs and runtime. |
| Multi-objective scoring | Combines normalized performance, cost, energy, and carbon indicators into GCHS. |
| Performance constraint | Filters candidate configurations using a throughput floor before ranking. |
| Explainability | Uses SHAP to examine global feature importance and individual predictions. |
| AWS-oriented workflow | Includes an AWS pilot pipeline and supporting EC2/CloudWatch/S3 implementation material. |

## 5. System Architecture

The high-level workflow is:

```text
        Workload / Cloud Telemetry
                    |
                    v
          Data Ingestion & Cleaning
                    |
                    v
        Feature Engineering & Splitting
                    |
                    v
          Machine Learning Models
                    |
                    v
       Workload / Response Prediction
                    |
                    v
       Cost, Energy & Carbon Estimation
                    |
                    v
        Green Cloud Health Score (GCHS)
                    |
                    v
       Performance-Constrained Ranking
                    |
                    v
          Recommended EC2 Configuration
                    |
                    v
              SHAP Explanations
```

The architecture figure is available at:

`results/figures/paper_page3_architecture.png`

![EGROF System Architecture](results/figures/paper_page3_architecture.png)

**Implementation note:** AWS services (including EC2, CloudWatch, Lambda, and S3) are used in the infrastructure/pilot workflow. The repository's notebooks perform the analytics, and the documented experiments can be run in Google Colab or Jupyter. The complete pipeline should not be interpreted as an always-on production deployment.

## 6. Methodology

### 6.1 Data ingestion and preprocessing

The notebooks cover the loading and preparation of workload and AWS pilot data. The Bitbrains pipeline includes cleaning, de-duplication, time-aware splitting, and lag-feature creation.

The documented lag features include previous observations at:

- t-1
- t-2
- t-3
- t-6

### 6.2 Prediction

Regression models are trained to predict the target variable for each experiment:

- Bitbrains experiment: next CPU usage in MHz.
- AWS pilot experiment: response time in milliseconds.

The two experiments use different targets and units. Their error values should not be compared directly.

### 6.3 Cost, energy, and carbon estimation

The AWS pilot uses documented estimation formulas.

**Average power**

\[
P_{avg} = P_{min} + (P_{max} - P_{min}) \times \frac{u}{100}
\]

where the documented assumptions are:

- \(P_{min} = 0.74\) W per vCPU
- \(P_{max} = 3.5\) W per vCPU
- \(u\) = CPU utilization percentage

**Energy**

\[
E = \frac{P_{avg} \times vCPUs \times hours \times PUE}{1000}
\]

where the documented PUE assumption is 1.135. Energy is expressed in kWh.

**Carbon emissions**

\[
C = E \times EF
\]

The documented emissions factor is \(EF = 0.379\) kgCO₂e/kWh, based on the stated US-East-1/eGRID assumption.

**Cost**

\[
Cost = price \times instances \times hours
\]

These are model-based estimates, not direct measurements of server energy consumption or a complete lifecycle carbon assessment. Results depend on the assumptions and region-specific factors used.

## 7. Machine Learning Models

The project compares the following regression algorithms:

| Model | Role |
|---|---|
| Random Forest Regressor | Ensemble baseline and selected AWS pilot model. |
| XGBoost Regressor | Gradient-boosted tree comparison model. |
| Decision Tree Regressor | Tree-based baseline in the AWS pilot. |
| Linear Regression | Linear baseline in the AWS pilot. |

Model evaluation uses:

- **MAE:** Mean Absolute Error
- **RMSE:** Root Mean Squared Error
- **R²:** Coefficient of Determination

## 8. Green Cloud Health Score

EGROF uses a composite **Green Cloud Health Score (GCHS)** to rank candidate configurations.

The documented approach normalizes four dimensions:

1. Cost
2. Energy consumption
3. Carbon emissions
4. Performance

Each dimension has an equal weight of 0.25 in the reported implementation. The score is then used to compare eligible configurations.

Before selecting the highest-scoring candidate, the optimizer applies a performance constraint:

\[
Throughput \geq 0.85 \times BestThroughput
\]

The recommendation is the eligible configuration with the highest GCHS.

This makes the recommendation a trade-off rather than a simple lowest-cost selection. The score depends on the candidate set, normalization, weights, and estimation assumptions.

## 9. Explainable AI with SHAP

EGROF uses **SHAP (SHapley Additive exPlanations)** to interpret the machine-learning model.

The project includes:

- **Global explanation:** ranks features by mean absolute SHAP value.
- **Local explanation:** examines feature contributions for an individual record.
- **Feature impact analysis:** helps identify which telemetry variables influence model predictions.

The AWS pilot's reported leading feature is `cpu_utilization_percent`.

SHAP explains model associations and feature contributions; it does not establish causal relationships.

## 10. Experimental Results

The following figures are reported in the repository's `results/RESULTS.md` and research paper. They are preliminary experimental results.

### 10.1 Bitbrains fastStorage experiment

Time-aware split: 1,000,000 training records and 300,000 test records. Target: next CPU usage in MHz.

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| Random Forest | 199.41 | 1112.30 | 0.927 |
| XGBoost | 203.14 | 1123.97 | 0.926 |

### 10.2 AWS pilot model comparison

Held-out test set: 15 records. Target: response time in milliseconds.

| Model | MAE (ms) | RMSE (ms) | R² |
|---|---:|---:|---:|
| Random Forest | 32.81 | 48.51 | 0.9095 |
| XGBoost | 40.02 | 61.46 | 0.8548 |
| Decision Tree | 43.53 | 77.09 | 0.7716 |
| Linear Regression | 112.80 | 166.27 | -0.0627 |

Random Forest achieved the strongest reported AWS pilot result among these models.

### 10.3 AWS pilot configuration comparison

The reported comparison applies the 85% throughput floor.

| Metric | t3.micro | t3.small |
|---|---:|---:|
| Runtime (hours) | 2.2979 | 2.1616 |
| Mean CPU utilization | 7.63% | 5.10% |
| Mean response time | 234.59 ms | 193.24 ms |
| Mean throughput | 98.49 RPS | 88.50 RPS |
| Estimated energy | 0.004388 kWh | 0.004017 kWh |
| Estimated carbon | 0.001663 kgCO₂e | 0.001523 kgCO₂e |
| Estimated cost | $0.0239 | $0.0450 |
| GCHS | 70 | 75 |

**Reported recommendation: t3.small.**

Compared with t3.micro, the reported t3.small result has:

- 8.44% lower estimated energy and carbon.
- 17.63% lower mean response time.
- 10.14% lower throughput, while remaining above the 83.72 RPS performance floor.
- 88.14% higher estimated cost.

This is a faster, lower-estimated-energy option at a cost premium; it is not a cost-saving recommendation. The five-point GCHS difference is small and may be sensitive to scoring weights.

### 10.4 SHAP findings

The AWS pilot's reported global mean absolute SHAP values include:

| Feature | Mean absolute SHAP |
|---|---:|
| cpu_utilization_percent | 113.79 |
| network_out_bytes | 21.07 |
| throughput_rps | 20.00 |
| network_in_bytes | 8.13 |
| memory_utilization_percent | 6.91 |
| disk_utilization_percent | 4.57 |

For the full result tables and further context, see [`results/RESULTS.md`](results/RESULTS.md).

## 11. Repository Structure

```text
EGROF/
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
│
├── notebooks/
│   ├── 01_Environment_Setup.ipynb
│   ├── 02_Bitbrains_ML_Pipeline.ipynb
│   └── 03_AWS_Pilot_Pipeline.ipynb
│
├── data/
│   └── aws_pilot/
│       ├── egrof_master_final.csv
│       ├── local_shap_all_records.csv
│       ├── global_shap.csv
│       └── aws_carbon_footprint_export.csv
│
├── results/
│   ├── RESULTS.md
│   └── figures/
│       ├── paper_page3_architecture.png
│       ├── paper_page4_model_results.png
│       └── paper_page5_recommendation_shap.png
│
├── literature/
│   ├── LITERATURE_REVIEW.md
│   └── research literature spreadsheets
│
├── paper/
│   └── EGROF_Research_Paper.pdf
│
├── docs/
│   └── project reports and implementation documentation
│
└── presentation/
    └── proposal and conference presentation files
```

## 12. Installation

### Prerequisites

- Python 3.9 or a compatible Python environment.
- Jupyter Notebook or Google Colab.
- Internet access for downloading the Bitbrains dataset.
- Kaggle access/credentials if required by the dataset download workflow.
- AWS credentials only if you choose to run the optional S3/AWS data-access path.

### Clone the repository

```bash
git clone https://github.com/<your-username>/EGROF.git
cd EGROF
```

Replace `<your-username>` with your GitHub username and adjust the repository URL if your repository has a different name.

### Create a virtual environment (recommended)

```bash
python -m venv .venv
```

Activate it:

**Windows**
```bash
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

### Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

The dependencies are listed in `requirements.txt`.

## 13. Running the Project

The notebooks are the main entry points for the experiments. They can be opened in Jupyter or uploaded to Google Colab.

### Experiment 1: Environment setup

Open:

```text
notebooks/01_Environment_Setup.ipynb
```

Use this notebook to prepare the execution environment.

### Experiment 2: Bitbrains workload prediction

Open:

```text
notebooks/02_Bitbrains_ML_Pipeline.ipynb
```

This notebook covers the Bitbrains fastStorage workload pipeline, model training/evaluation, and the associated optimization and explainability workflow.

The raw Bitbrains traces are not included in this repository. The notebook uses the Kaggle dataset workflow documented in the project:

`gauravdhamane/gwa-bitbrains`

Download/access the dataset as prompted by the notebook and configure Kaggle credentials in your environment. Do not commit Kaggle tokens or other secrets.

### Experiment 3: AWS pilot pipeline

Open:

```text
notebooks/03_AWS_Pilot_Pipeline.ipynb
```

The AWS pilot notebook uses the repository's prepared data:

```text
data/aws_pilot/egrof_master_final.csv
```

It covers model training and comparison, resource and instance analysis, sustainability estimation, GCHS scoring, recommendation generation, and SHAP explanations.

The notebook also contains AWS-related workflow material. If using the optional S3 access path, configure your own AWS credentials securely. No AWS keys should be added to the repository.

> **Reproducibility note:** Run notebook cells in order and review the configuration/data-source cells before execution. Cloud resource availability, dataset access, package versions, and AWS permissions may affect results.

## 14. Dataset and Data Sources

### Bitbrains workload data

The Bitbrains GWA-T-12 fastStorage workload trace is used for the large-scale workload prediction experiment. The raw trace is downloaded through the notebook workflow and is not stored in this repository.

### AWS pilot data

The `data/aws_pilot/` directory contains the prepared pilot dataset and supporting SHAP and carbon-footprint export files.

The AWS pilot dataset is small: 72 records are documented, with 15 held-out records in the reported model evaluation.

The AWS Customer Carbon Footprint Tool export is an account-level cross-check, not per-instance metered energy data. The account ID column has been anonymized in the repository.

**Data-use caution:** Check the terms and access conditions of external datasets before use. Do not publish credentials, private telemetry, account identifiers, or other sensitive information.

## 15. Technology Stack

| Category | Tools / Technologies |
|---|---|
| Programming language | Python |
| Data processing | NumPy, Pandas |
| Machine learning | Scikit-learn, XGBoost |
| Explainable AI | SHAP |
| Visualization | Matplotlib, Seaborn, Plotly |
| Notebook environment | Jupyter Notebook, Google Colab |
| Cloud infrastructure and telemetry | AWS EC2, CloudWatch, S3, Lambda |
| Supporting formats | CSV, Excel, PDF, DOCX, Jupyter Notebook |

## 16. Limitations and Future Work

The current results should be interpreted in light of the following limitations documented in the project:

- The AWS pilot contains 72 records, with only 15 records in the held-out test set.
- Energy and carbon values are modeled estimates, not direct server-level measurements.
- Throughput is used both as an input and as an optimization outcome; an ablation study is needed to investigate this relationship.
- The instance types were observed in different time windows, which may affect comparability.
- The baseline comparisons B1–B3 are not independently separable with only two candidate configurations.
- SHAP explanation stability has not yet been tested.
- SageMaker retraining was not executed as part of the reported experiments.
- The small GCHS margin between the two reported candidates may be sensitive to score weights and assumptions.

### Potential future improvements

- Collect a larger, longer-duration AWS telemetry dataset across more instance families and workload types.
- Validate modeled energy and carbon estimates against suitable measured or provider-reported data.
- Evaluate additional regions and region-specific carbon-intensity factors.
- Perform ablation studies to test feature leakage and the effect of throughput-related inputs.
- Test recommendation stability under different GCHS weights and performance constraints.
- Evaluate SHAP stability and explanation quality across datasets and model versions.
- Implement and evaluate automated retraining and deployment workflows.

These are potential extensions, not claims of completed functionality.

## 17. Research and References

The repository includes the research paper and a literature review:

- [`paper/EGROF_Research_Paper.pdf`](paper/EGROF_Research_Paper.pdf)
- [`literature/LITERATURE_REVIEW.md`](literature/LITERATURE_REVIEW.md)
- [`results/RESULTS.md`](results/RESULTS.md)

The project also references the BHyPreC work:

Karim et al., *BHyPreC: A Novel Bi-LSTM Based Hybrid Recurrent Neural Network Model to Predict the CPU Workload of Cloud Virtual Machine*, IEEE.

Please consult the paper and literature review files for the project's detailed academic references and research positioning.

## 18. License

This project is distributed under the MIT License. See the [`LICENSE`](LICENSE) file for details.

## 19. Acknowledgements

Developed as a research and project-based learning initiative at **Sharda University**.

**Project contributors**
- Swagata Sinha
- Sandeep Kumar
- Gaurav Raj

---

<p align="center">
  <strong>EGROF — Making cloud resource recommendations more sustainable and explainable.</strong>
</p>
