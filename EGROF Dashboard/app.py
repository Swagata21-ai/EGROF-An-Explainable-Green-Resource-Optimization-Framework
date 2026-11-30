import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path


# ============================================================
# EGROF — Explainable Green Resource Optimization Framework
# Sustainable AWS Cloud | Research Dashboard
# ============================================================

st.set_page_config(
    page_title="EGROF Dashboard",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

MASTER_FILE = DATA_DIR / "egrofof_quicksight_master_final.csv"
GLOBAL_SHAP_FILE = DATA_DIR / "egrofof_global_shap.csv"
LOCAL_SHAP_FILE = DATA_DIR / "egrofof_local_shap_all_records.csv"
AWS_SUSTAINABILITY_FILE = DATA_DIR / "egrofof_aws_sustainability.csv"


# ============================================================
# FINAL EGROF RESULTS — DO NOT CHANGE
# ============================================================

RF_MAE = 32.8112
RF_RMSE = 48.5125
RF_R2 = 0.9095

LR_MAE = 112.8013
LR_RMSE = 166.2728
LR_R2 = -0.0627

DT_MAE = 43.5255
DT_RMSE = 77.0869
DT_R2 = 0.7716

XGB_MAE = 40.0181
XGB_RMSE = 61.4579
XGB_R2 = 0.8548

RECOMMENDED_INSTANCE = "t3.small"

GCHI_SCORES = {
    "t3.micro": 70.0,
    "t3.small": 75.0,
}

PERFORMANCE_FLOOR = 0.85

BEST_OBSERVED_THROUGHPUT = 98.491806
MIN_ACCEPTABLE_THROUGHPUT = (
    BEST_OBSERVED_THROUGHPUT * PERFORMANCE_FLOOR
)

# Pilot sustainability estimates.
MIN_WATTS = 0.74
MAX_WATTS = 3.50
AWS_PUE = 1.135
CARBON_FACTOR_G_PER_KWH = 379.0

PILOT_SUSTAINABILITY = pd.DataFrame(
    {
        "Instance Type": ["t3.micro", "t3.small"],
        "Runtime (h)": [2.297900, 2.161579],
        "Mean CPU (%)": [7.630358, 5.104849],
        "Mean Response (ms)": [234.593542, 193.236931],
        "Mean Throughput (RPS)": [98.491806, 88.504167],
        "Energy (kWh)": [0.004388, 0.004017],
        "Carbon (kgCO2e)": [0.001663, 0.001523],
        "Cost (USD)": [0.023898, 0.044961],
    }
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>
    .stApp {
        background: #f5f9f8;
        color: #172522;
    }

    [data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #dce8e5;
    }

    .egrof-brand {
        font-size: 32px;
        font-weight: 850;
        color: #153d35;
        letter-spacing: -1px;
        margin-bottom: 0;
    }

    .egrof-tagline {
        color: #6c7f7a;
        font-size: 12px;
        line-height: 1.4;
    }

    .hero {
        background:
            radial-gradient(circle at 88% 20%, rgba(22,134,111,0.13), transparent 28%),
            radial-gradient(circle at 12% 85%, rgba(72,160,120,0.10), transparent 30%),
            linear-gradient(135deg, #e9f8f2 0%, #ffffff 58%, #f1faf6 100%);
        border: 1px solid #cfe7df;
        border-radius: 22px;
        padding: 30px;
        margin-bottom: 22px;
        box-shadow: 0 8px 30px rgba(19, 83, 68, 0.08);
        position: relative;
        overflow: hidden;
    }

    .hero:after {
        content: "♻  •  ☁  •  ⚡  •  🌱";
        position: absolute;
        right: 28px;
        bottom: 22px;
        font-size: 22px;
        opacity: 0.35;
        letter-spacing: 5px;
    }

    .hero-title {
        font-size: 38px;
        font-weight: 850;
        color: #153d35;
        margin-bottom: 5px;
    }

    .hero-subtitle {
        color: #637671;
        font-size: 15px;
    }

    .section-title {
        font-size: 24px;
        font-weight: 800;
        color: #173c35;
        margin-top: 24px;
        margin-bottom: 6px;
    }

    .section-subtitle {
        color: #70817d;
        font-size: 14px;
        margin-bottom: 18px;
    }

    .kpi {
        background: linear-gradient(145deg, #ffffff, #f7fcfa);
        border: 1px solid #d9e9e4;
        border-radius: 17px;
        padding: 19px;
        min-height: 120px;
        box-shadow: 0 6px 20px rgba(20, 70, 60, 0.06);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }

    .kpi:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 26px rgba(20, 70, 60, 0.10);
    }

    .kpi-label {
        color: #71827e;
        font-size: 12px;
        margin-bottom: 8px;
    }

    .kpi-value {
        color: #153d35;
        font-size: 27px;
        font-weight: 800;
    }

    .kpi-note {
        color: #81908c;
        font-size: 11px;
        margin-top: 6px;
    }

    .info-card {
        background: #ffffff;
        border: 1px solid #dce8e5;
        border-radius: 15px;
        padding: 18px;
        margin: 7px 0;
        box-shadow: 0 3px 12px rgba(20, 70, 60, 0.04);
    }

    .insight-card {
        background: #edf8f4;
        border-left: 5px solid #16866f;
        border-radius: 12px;
        padding: 16px 19px;
        margin: 12px 0;
    }

    .warning-card {
        background: #fff8e8;
        border-left: 5px solid #d49a25;
        border-radius: 12px;
        padding: 16px 19px;
        margin: 12px 0;
    }

    .recommend-card {
        background: linear-gradient(135deg, #e8f7f1, #ffffff);
        border: 1px solid #b9ddd3;
        border-radius: 17px;
        padding: 22px;
        margin: 14px 0;
    }

    .method-card {
        background: #ffffff;
        border: 1px solid #dce8e5;
        border-radius: 14px;
        padding: 18px;
        margin: 10px 0;
    }

    .eco-badge {
        display: inline-block;
        padding: 6px 11px;
        border-radius: 999px;
        background: #e7f6f0;
        color: #176c5b;
        border: 1px solid #c6e3d9;
        font-size: 12px;
        font-weight: 700;
        margin-bottom: 10px;
    }

    .pipeline-card {
        background: #ffffff;
        border: 1px solid #dce8e5;
        border-radius: 15px;
        padding: 16px 12px;
        text-align: center;
        min-height: 118px;
        box-shadow: 0 4px 15px rgba(20, 70, 60, 0.05);
    }

    .pipeline-number {
        width: 34px;
        height: 34px;
        line-height: 34px;
        margin: 0 auto 8px auto;
        border-radius: 50%;
        background: #e5f5ef;
        color: #176c5b;
        font-weight: 800;
    }

    .eco-stat {
        background: linear-gradient(135deg, #eff9f5, #ffffff);
        border: 1px solid #cfe5dd;
        border-radius: 16px;
        padding: 18px;
        text-align: center;
    }

    .eco-stat-value {
        font-size: 25px;
        font-weight: 800;
        color: #145445;
    }

    .eco-stat-label {
        color: #6f817c;
        font-size: 12px;
        margin-top: 5px;
    }

    hr {
        border: 0;
        border-top: 1px solid #dfeae7;
    }

    .footer {
        text-align: center;
        color: #7a8985;
        font-size: 11px;
        padding: 35px 0 10px 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# DATA LOADING
# ============================================================

@st.cache_data
def load_csv(path):
    if not path.exists():
        return None

    try:
        return pd.read_csv(path)
    except Exception as exc:
        st.error(f"Could not read {path.name}: {exc}")
        return None


master = load_csv(MASTER_FILE)
global_shap = load_csv(GLOBAL_SHAP_FILE)
local_shap = load_csv(LOCAL_SHAP_FILE)
aws_sustainability = load_csv(AWS_SUSTAINABILITY_FILE)


# ============================================================
# REQUIRED FILE CHECK
# ============================================================

required_files = [
    MASTER_FILE,
    GLOBAL_SHAP_FILE,
    LOCAL_SHAP_FILE,
    AWS_SUSTAINABILITY_FILE,
]

missing_files = [
    file.name for file in required_files if not file.exists()
]

if missing_files:
    st.error("EGROF data files are missing.")

    st.write("Required files inside the `data` folder:")

    for filename in missing_files:
        st.write(f"❌ {filename}")

    st.info(
        "Create the folder structure: "
        "`EGROF Dashboard/data/` and place all four CSV files inside it."
    )

    st.stop()


if master is None:
    st.error("The master EGROF dataset could not be loaded.")
    st.stop()


# ============================================================
# SHARED COLUMN DEFINITIONS
# ============================================================

response_col = "response_time_ms"
throughput_col = "throughput_rps"
cpu_col = "cpu_utilization_percent"

prediction_col = (
    "predicted_response_time_ms"
    if "predicted_response_time_ms" in master.columns
    else None
)


def find_column(df, candidates):
    if df is None:
        return None

    for column in candidates:
        if column in df.columns:
            return column

    return None

# Shared master-dataset columns — defined BEFORE any page logic.
# This prevents NameError when Streamlit executes a selected page.

prediction_col = (
    "predicted_response_time_ms"
    if "predicted_response_time_ms" in master.columns
    else None
)


instance_col = find_column(
    master,
    [
        "instance_type",
        "instance",
        "Instance",
    ],
)

scenario_col = find_column(
    master,
    [
        "workload_scenario",
        "scenario",
        "Scenario",
    ],
)

timestamp_col = find_column(
    master,
    [
        "timestamp",
        "Timestamp",
        "datetime",
        "date_time",
    ],
)


# ============================================================
# HELPERS
# ============================================================

def safe_mean(df, column):
    if column is None or column not in df.columns or len(df) == 0:
        return np.nan
    return pd.to_numeric(df[column], errors="coerce").mean()


def safe_sum(df, column):
    if column is None or column not in df.columns or len(df) == 0:
        return np.nan
    return pd.to_numeric(df[column], errors="coerce").sum()


def fmt(value, decimals=2):
    if pd.isna(value):
        return "N/A"
    return f"{value:,.{decimals}f}"


def metric_card(label, value, note=""):
    st.markdown(
        f"""
        <div class="kpi">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_header(title, subtitle):
    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="section-subtitle">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def chart_layout(fig, height=430):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=20, r=20, t=55, b=20),
        legend_title_text="",
    )
    return fig


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.markdown(
    '<div class="egrof-brand">🌱 EGROF</div>',
    unsafe_allow_html=True,
)

st.sidebar.markdown(
    '<div class="egrof-tagline">'
    'Explainable Green Resource Optimization Framework'
    '</div>',
    unsafe_allow_html=True,
)

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Overview",
        "📡 AWS Workload",
        "🤖 ML Prediction",
        "🔍 Explainability",
        "🌍 Sustainability",
        "⚙️ Optimization",
        "📊 Data Explorer",
        "ℹ️ Methodology",
    ],
)

st.sidebar.markdown("---")

st.sidebar.info(
    "Observe → Predict → Explain → Measure → Optimize → Recommend"
)

st.sidebar.caption(
    f"Records loaded: {len(master):,}"
)


# ============================================================
# PAGE 1 — OVERVIEW
# ============================================================

if page == "🏠 Overview":

    st.markdown(
        """
        <div class="hero">
            <div class="eco-badge">🌱 SUSTAINABLE CLOUD INTELLIGENCE</div>
            <div class="hero-title">EGROF Dashboard</div>
            <div class="hero-subtitle">
                Explainable Green Resource Optimization Framework
                for Sustainable AWS Cloud
            </div>
            <br>
            EGROF integrates real AWS workload telemetry,
            machine learning, explainable AI, sustainability
            estimation and resource optimization into a unified
            decision-support framework.
        </div>
        """,
        unsafe_allow_html=True,
    )

    total_records = len(master)
    avg_response = safe_mean(master, response_col)
    avg_cpu = safe_mean(master, cpu_col)
    avg_throughput = safe_mean(master, throughput_col)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "AWS Records",
            f"{total_records:,}",
            "Real AWS telemetry",
        )

    with c2:
        metric_card(
            "RF R²",
            f"{RF_R2:.4f}",
            "Response-time prediction",
        )

    with c3:
        metric_card(
            "GCHI / GCHS",
            "75/100",
            "t3.small current score",
        )

    with c4:
        metric_card(
            "Recommended",
            RECOMMENDED_INSTANCE,
            "Current EGROF decision",
        )

    page_header(
        "EGROF Decision Pipeline",
        "The complete research workflow from cloud observation to explainable recommendation.",
    )

    pipeline = [
        ("01", "Observe", "CloudWatch telemetry"),
        ("02", "Predict", "4 ML models"),
        ("03", "Explain", "SHAP"),
        ("04", "Measure", "Green metrics"),
        ("05", "Optimize", "Performance + sustainability"),
        ("06", "Recommend", "Explainable decision"),
    ]

    cols = st.columns(6)

    for col, (number, title, description) in zip(cols, pipeline):
        with col:
            st.markdown(
                f"""
                <div class="pipeline-card">
                    <div class="pipeline-number">{number}</div>
                    <b>{title}</b>
                    <br>
                    <span style="color:#71827e;font-size:11px;">
                        {description}
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    page_header(
        "Current Workload Snapshot",
        "Aggregate statistics from the loaded AWS telemetry.",
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card(
            "Mean Response",
            f"{fmt(avg_response)} ms",
        )

    with c2:
        metric_card(
            "Mean CPU",
            f"{fmt(avg_cpu)}%",
        )

    with c3:
        metric_card(
            "Mean Throughput",
            f"{fmt(avg_throughput)} RPS",
        )

    page_header(
        "Green Cloud Snapshot",
        "The current pilot connects performance, energy, carbon and sustainability scoring.",
    )

    eco_cols = st.columns(4)

    eco_items = [
        ("🌱", "t3.small", "Recommended configuration"),
        ("⚡", "0.004017 kWh", "Estimated pilot energy"),
        ("♻️", "0.001523 kgCO₂e", "Estimated pilot carbon"),
        ("🏆", "75 / 100", "Current GCHI / GCHS"),
    ]

    for col, (icon, value, label) in zip(eco_cols, eco_items):
        with col:
            st.markdown(
                f"""
                <div class="eco-stat">
                    <div style="font-size:22px;">{icon}</div>
                    <div class="eco-stat-value">{value}</div>
                    <div class="eco-stat-label">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    page_header(
        "ML Model Performance",
        "Final evaluation results used by EGROF.",
    )

    model_df = pd.DataFrame(
        {
            "Model": [
                "Random Forest",
                "XGBoost",
                "Linear Regression",
                "Decision Tree",
            ],
            "MAE (ms)": [RF_MAE, XGB_MAE, LR_MAE, DT_MAE],
            "RMSE (ms)": [RF_RMSE, XGB_RMSE, LR_RMSE, DT_RMSE],
            "R²": [RF_R2, XGB_R2, LR_R2, DT_R2],
        }
    )

    st.dataframe(
        model_df,
        width="stretch",
        hide_index=True,
    )

    st.success(
        "Random Forest is the selected model in the four-model experiment "
        "because it achieved the highest R² on the held-out test set."
    )


# ============================================================
# PAGE 2 — AWS WORKLOAD
# ============================================================

elif page == "📡 AWS Workload":

    page_header(
        "AWS Workload Monitoring",
        "Explore real AWS EC2 workload telemetry used by EGROF.",
    )

    if instance_col is None:
        st.error("The master dataset does not contain an instance column.")
        st.stop()

    col1, col2 = st.columns(2)

    instance_options = sorted(
        master[instance_col]
        .dropna()
        .astype(str)
        .unique()
    )

    with col1:
        selected_instance = st.selectbox(
            "EC2 Instance Type",
            ["All"] + instance_options,
        )

    with col2:
        if scenario_col:
            scenario_options = sorted(
                master[scenario_col]
                .dropna()
                .astype(str)
                .unique()
            )

            selected_scenario = st.selectbox(
                "Workload Scenario",
                ["All"] + scenario_options,
            )
        else:
            selected_scenario = "All"
            st.caption("Workload scenario column not available.")

    filtered = master.copy()

    if selected_instance != "All":
        filtered = filtered[
            filtered[instance_col].astype(str)
            == selected_instance
        ]

    if (
        scenario_col
        and selected_scenario != "All"
    ):
        filtered = filtered[
            filtered[scenario_col].astype(str)
            == selected_scenario
        ]

    st.write(f"Showing **{len(filtered):,}** records.")

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card(
            "Records",
            f"{len(filtered):,}",
        )

    with c2:
        metric_card(
            "Mean Response",
            f"{fmt(safe_mean(filtered, response_col))} ms",
        )

    with c3:
        metric_card(
            "Mean Throughput",
            f"{fmt(safe_mean(filtered, throughput_col))} RPS",
        )

    if filtered.empty:
        st.warning("No records match the selected filters.")
        st.stop()

    if (
        timestamp_col
        and cpu_col in filtered.columns
    ):
        page_header(
            "CPU Utilization",
            "Observed CPU utilization over the telemetry collection period.",
        )

        plot_df = filtered.copy()
        plot_df[timestamp_col] = pd.to_datetime(
            plot_df[timestamp_col],
            errors="coerce",
        )

        plot_df = plot_df.dropna(
            subset=[timestamp_col, cpu_col]
        )

        fig = px.line(
            plot_df,
            x=timestamp_col,
            y=cpu_col,
            color=instance_col,
            markers=True,
            labels={
                timestamp_col: "Timestamp",
                cpu_col: "CPU Utilization (%)",
            },
        )

        st.plotly_chart(
            chart_layout(fig),
            width="stretch",
        )

    if (
        cpu_col in filtered.columns
        and response_col in filtered.columns
    ):
        page_header(
            "CPU Utilization vs Response Time",
            "Relationship between resource utilization and observed latency.",
        )

        hover_columns = []

        if scenario_col:
            hover_columns.append(scenario_col)

        if throughput_col in filtered.columns:
            hover_columns.append(throughput_col)

        fig = px.scatter(
            filtered,
            x=cpu_col,
            y=response_col,
            color=instance_col,
            hover_data=hover_columns,
            labels={
                cpu_col: "CPU Utilization (%)",
                response_col: "Response Time (ms)",
            },
        )

        st.plotly_chart(
            chart_layout(fig),
            width="stretch",
        )

    if (
        throughput_col in filtered.columns
        and instance_col in filtered.columns
    ):
        page_header(
            "Throughput Distribution",
            "Observed request throughput across instance configurations.",
        )

        fig = px.box(
            filtered,
            x=instance_col,
            y=throughput_col,
            color=instance_col,
            labels={
                instance_col: "Instance Type",
                throughput_col: "Throughput (RPS)",
            },
        )

        st.plotly_chart(
            chart_layout(fig),
            width="stretch",
        )


# ============================================================
# PAGE 3 — ML PREDICTION
# ============================================================

elif page == "🤖 ML Prediction":

    page_header(
        "ML Prediction",
        "EGROF predicts response time using AWS workload and resource-utilization features.",
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card(
            "MAE",
            f"{RF_MAE:.4f} ms",
            "Random Forest",
        )

    with c2:
        metric_card(
            "RMSE",
            f"{RF_RMSE:.4f} ms",
            "Random Forest",
        )

    with c3:
        metric_card(
            "R²",
            f"{RF_R2:.4f}",
            "Random Forest",
        )

    st.success(
        "Random Forest is the selected prediction model in the four-model "
        "comparison, based on the highest held-out-test R²."
    )

    page_header(
        "Model Comparison",
        "Lower MAE/RMSE and higher R² indicate better prediction quality.",
    )

    model_df = pd.DataFrame(
        {
            "Model": [
                "Random Forest",
                "XGBoost",
                "Linear Regression",
                "Decision Tree",
            ],
            "MAE (ms)": [RF_MAE, XGB_MAE, LR_MAE, DT_MAE],
            "RMSE (ms)": [RF_RMSE, XGB_RMSE, LR_RMSE, DT_RMSE],
            "R²": [RF_R2, XGB_R2, LR_R2, DT_R2],
        }
    )

    st.dataframe(
        model_df,
        width="stretch",
        hide_index=True,
    )

    fig = go.Figure()

    for model_name, mae, rmse in [
        ("Random Forest", RF_MAE, RF_RMSE),
        ("XGBoost", XGB_MAE, XGB_RMSE),
        ("Linear Regression", LR_MAE, LR_RMSE),
        ("Decision Tree", DT_MAE, DT_RMSE),
    ]:
        fig.add_trace(
            go.Bar(
                name=model_name,
                x=["MAE", "RMSE"],
                y=[mae, rmse],
            )
        )

    fig.update_layout(
        barmode="group",
        yaxis_title="Error (ms)",
    )

    st.plotly_chart(
        chart_layout(fig),
        width="stretch",
    )

    page_header(
        "Prediction Features",
        "Inputs used by the final response-time prediction model.",
    )

    feature_df = pd.DataFrame(
        {
            "Feature": [
                "cpu_utilization_percent",
                "memory_utilization_percent",
                "disk_utilization_percent",
                "network_in_bytes",
                "network_out_bytes",
                "throughput_rps",
            ],
            "Role": [
                "Resource utilization",
                "Resource utilization",
                "Resource utilization",
                "Network workload",
                "Network workload",
                "Workload intensity",
            ],
        }
    )

    st.dataframe(
        feature_df,
        width="stretch",
        hide_index=True,
    )

    st.markdown(
        """
        <div class="insight-card">
            <b>Prediction target:</b>
            <code>response_time_ms</code>
            <br><br>
            EGROF uses the observed workload/resource features to
            estimate response time and then passes the model output
            into the explainability and optimization stages.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if prediction_col:
        page_header(
            "Actual vs Predicted Response Time",
            "Comparison using the prediction column present in the master dataset.",
        )

        plot_df = master[
            [response_col, prediction_col]
        ].copy()

        plot_df = plot_df.apply(
            pd.to_numeric,
            errors="coerce",
        ).dropna()

        if not plot_df.empty:

            fig = px.scatter(
                plot_df,
                x=response_col,
                y=prediction_col,
                labels={
                    response_col: "Actual Response Time (ms)",
                    prediction_col: "Predicted Response Time (ms)",
                },
            )

            low = min(
                plot_df[response_col].min(),
                plot_df[prediction_col].min(),
            )

            high = max(
                plot_df[response_col].max(),
                plot_df[prediction_col].max(),
            )

            fig.add_trace(
                go.Scatter(
                    x=[low, high],
                    y=[low, high],
                    mode="lines",
                    name="Ideal Prediction",
                    line=dict(dash="dash"),
                )
            )

            st.plotly_chart(
                chart_layout(fig),
                width="stretch",
            )

    else:
        st.info(
            "No predicted_response_time_ms column is present in the "
            "master CSV, so the actual-vs-predicted chart is unavailable."
        )


# ============================================================
# PAGE 4 — EXPLAINABILITY
# ============================================================

elif page == "🔍 Explainability":

    page_header(
        "Explainable AI",
        "SHAP explains which workload features influence EGROF predictions.",
    )

    if global_shap is None:
        st.warning("Global SHAP dataset is unavailable.")
    else:

        global_feature_col = find_column(
            global_shap,
            ["feature", "Feature", "feature_name"],
        )

        global_value_col = find_column(
            global_shap,
            [
                "mean_abs_shap",
                "mean_absolute_shap",
                "mean_abs_SHAP",
                "shap_value",
            ],
        )

        if global_feature_col and global_value_col:

            shap_df = global_shap.copy()

            shap_df[global_value_col] = pd.to_numeric(
                shap_df[global_value_col],
                errors="coerce",
            )

            shap_df = shap_df.dropna(
                subset=[global_value_col]
            )

            shap_df = shap_df.sort_values(
                global_value_col,
                ascending=True,
            )

            page_header(
                "Global Feature Importance",
                "Mean absolute SHAP values show the overall explanatory importance of each feature.",
            )

            fig = px.bar(
                shap_df,
                x=global_value_col,
                y=global_feature_col,
                orientation="h",
                labels={
                    global_value_col: "Mean |SHAP Value|",
                    global_feature_col: "Feature",
                },
            )

            st.plotly_chart(
                chart_layout(fig),
                width="stretch",
            )

            top_row = shap_df.iloc[-1]

            st.markdown(
                f"""
                <div class="insight-card">
                    <b>Key global finding</b><br><br>
                    <strong>{top_row[global_feature_col]}</strong>
                    is the strongest explanatory feature with
                    mean |SHAP| =
                    <strong>{top_row[global_value_col]:.4f}</strong>.
                </div>
                """,
                unsafe_allow_html=True,
            )

        else:
            st.warning(
                "Expected global SHAP columns were not found."
            )

    # --------------------------------------------------------
    # LOCAL SHAP
    # --------------------------------------------------------

    page_header(
        "Per-Record Local Explanation",
        "Inspect the actual row-specific SHAP values for individual records.",
    )

    if local_shap is None:
        st.warning("Local SHAP dataset is unavailable.")
    else:

        local_instance_col = find_column(
            local_shap,
            ["instance_type", "instance", "Instance"],
        )

        local_scenario_col = find_column(
            local_shap,
            ["workload_scenario", "scenario", "Scenario"],
        )

        local_feature_col = find_column(
            local_shap,
            ["feature", "Feature", "feature_name"],
        )

        local_value_col = find_column(
            local_shap,
            ["shap_value", "SHAP_value", "shap"],
        )

        # Case 1: long-form SHAP data
        if (
            local_feature_col
            and local_value_col
        ):

            local_work = local_shap.copy()

            local_work[local_value_col] = pd.to_numeric(
                local_work[local_value_col],
                errors="coerce",
            )

            local_work = local_work.dropna(
                subset=[local_value_col]
            )

            record_columns = [
                col for col in [
                    "record_id",
                    "row_id",
                    "index",
                    "record",
                    "timestamp",
                ]
                if col in local_work.columns
            ]

            if record_columns:
                record_col = record_columns[0]
                records = (
                    local_work[record_col]
                    .dropna()
                    .unique()
                    .tolist()
                )

                selected_record = st.selectbox(
                    "Select Record",
                    records,
                )

                selected_local = local_work[
                    local_work[record_col] == selected_record
                ].copy()

            elif local_instance_col:
                instances = sorted(
                    local_work[local_instance_col]
                    .dropna()
                    .astype(str)
                    .unique()
                )

                selected_instance = st.selectbox(
                    "Select Instance",
                    instances,
                )

                selected_local = local_work[
                    local_work[local_instance_col]
                    .astype(str)
                    == selected_instance
                ].copy()

            else:
                selected_local = local_work.copy()

            selected_local = selected_local.sort_values(
                local_value_col
            )

            if not selected_local.empty:

                fig = px.bar(
                    selected_local,
                    x=local_value_col,
                    y=local_feature_col,
                    orientation="h",
                    labels={
                        local_value_col: "SHAP Value",
                        local_feature_col: "Feature",
                    },
                )

                st.plotly_chart(
                    chart_layout(fig),
                    width="stretch",
                )

                st.info(
                    "These are the actual SHAP values associated with "
                    "the selected record/configuration. EGROF does not "
                    "broadcast one SHAP value across all records."
                )

        # Case 2: wide-format summary already containing top feature
        elif "local_top_shap_feature" in local_shap.columns:

            record_options = list(range(len(local_shap)))

            selected_index = st.selectbox(
                "Select Record",
                record_options,
            )

            selected = local_shap.iloc[selected_index]

            c1, c2, c3 = st.columns(3)

            with c1:
                st.metric(
                    "Instance",
                    selected.get(
                        "instance_type",
                        "N/A",
                    ),
                )

            with c2:
                st.metric(
                    "Scenario",
                    selected.get(
                        "workload_scenario",
                        "N/A",
                    ),
                )

            with c3:
                response = selected.get(
                    "response_time_ms",
                    np.nan,
                )

                st.metric(
                    "Actual Response",
                    (
                        f"{float(response):.2f} ms"
                        if pd.notna(response)
                        else "N/A"
                    ),
                )

            top_feature = selected.get(
                "local_top_shap_feature",
                "N/A",
            )

            top_value = selected.get(
                "local_top_shap_value",
                np.nan,
            )

            impact = selected.get(
                "local_shap_impact",
                "N/A",
            )

            st.markdown(
                f"""
                <div class="insight-card">
                    <b>Top contributing feature</b><br><br>
                    <strong>{top_feature}</strong>
                    → SHAP value:
                    <strong>{fmt(top_value, 4)}</strong>
                    → <strong>{impact}</strong>
                </div>
                """,
                unsafe_allow_html=True,
            )

        else:
            st.warning(
                "The local SHAP CSV format could not be recognized."
            )


# ============================================================
# PAGE 5 — SUSTAINABILITY
# ============================================================

elif page == "🌍 Sustainability":

    page_header(
        "Sustainability Assessment",
        "Estimated energy, carbon and cost assessment for the AWS pilot.",
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card(
            "t3.small Energy",
            "0.004017 kWh",
            "Estimated pilot value",
        )

    with c2:
        metric_card(
            "t3.small Carbon",
            "0.001523 kgCO₂e",
            "Estimated pilot value",
        )

    with c3:
        metric_card(
            "t3.small Cost",
            "$0.044961",
            "Observed pilot cost",
        )

    page_header(
        "Final Pilot Sustainability Comparison",
        "Canonical EGROF pilot values for the two observed EC2 configurations.",
    )

    display_df = PILOT_SUSTAINABILITY.copy()

    for col in display_df.columns:
        if col != "Instance Type":
            display_df[col] = pd.to_numeric(
                display_df[col],
                errors="coerce",
            )

    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True,
    )

    page_header(
        "Energy Comparison",
        "Estimated energy consumption during the pilot runtime.",
    )

    fig = px.bar(
        PILOT_SUSTAINABILITY,
        x="Instance Type",
        y="Energy (kWh)",
        text="Energy (kWh)",
        labels={
            "Energy (kWh)": "Estimated Energy (kWh)",
        },
    )

    fig.update_traces(
        texttemplate="%{text:.6f}",
        textposition="outside",
    )

    st.plotly_chart(
        chart_layout(fig, 400),
        width="stretch",
    )

    page_header(
        "Carbon Comparison",
        "Estimated carbon emissions derived from the energy model and carbon factor.",
    )

    fig = px.bar(
        PILOT_SUSTAINABILITY,
        x="Instance Type",
        y="Carbon (kgCO2e)",
        text="Carbon (kgCO2e)",
        labels={
            "Carbon (kgCO2e)": "Estimated Carbon (kgCO₂e)",
        },
    )

    fig.update_traces(
        texttemplate="%{text:.6f}",
        textposition="outside",
    )

    st.plotly_chart(
        chart_layout(fig, 400),
        width="stretch",
    )

    st.markdown(
        """
        <div class="warning-card">
            <b>Research limitation</b><br><br>
            The energy and carbon values are <strong>estimated pilot values</strong>,
            not direct physical measurements of AWS hardware.
            They are intended for comparative sustainability analysis
            within EGROF.
        </div>
        """,
        unsafe_allow_html=True,
    )

    page_header(
        "Energy Estimation Method",
        "CCF-inspired power estimation used in the EGROF pilot.",
    )

    st.markdown(
        f"""
        <div class="method-card">

        <b>Average Watts</b>

        <br><br>

        Average Watts =
        Minimum Watts + CPU Utilization ×
        (Maximum Watts − Minimum Watts)

        <br><br>

        Minimum Watts: <strong>{MIN_WATTS} W</strong><br>
        Maximum Watts: <strong>{MAX_WATTS} W</strong><br>
        AWS PUE: <strong>{AWS_PUE}</strong><br>
        Carbon factor: <strong>{CARBON_FACTOR_G_PER_KWH} gCO₂e/kWh</strong>

        </div>
        """,
        unsafe_allow_html=True,
    )

    page_header(
        "AWS-Reported Sustainability Data",
        "Provider-reported account/service/region information is kept separate from EGROF instance-level estimates.",
    )

    if aws_sustainability is not None:
        st.dataframe(
            aws_sustainability.head(100),
            width="stretch",
            hide_index=True,
        )
    else:
        st.info(
            "AWS sustainability dataset could not be loaded."
        )


# ============================================================
# PAGE 6 — OPTIMIZATION
# ============================================================

elif page == "⚙️ Optimization":

    page_header(
        "EGROF Optimization Recommendation",
        "Resource selection using performance and sustainability evidence.",
    )

    st.markdown(
        """
        <div class="recommend-card">
            <b>Current EGROF Recommendation</b><br><br>
            <span style="font-size:25px;font-weight:800;color:#153d35;">
                t3.small
            </span>
            <br><br>
            t3.small provides the best current GCHI/GCHS score while
            satisfying the required performance floor and providing
            lower mean response time.
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "GCHI / GCHS",
            "75/100",
            "t3.small",
        )

    with c2:
        metric_card(
            "Performance Floor",
            "85%",
            "Required threshold",
        )

    with c3:
        metric_card(
            "Min Throughput",
            f"{MIN_ACCEPTABLE_THROUGHPUT:.4f}",
            "RPS",
        )

    with c4:
        metric_card(
            "Best Observed Throughput",
            f"{BEST_OBSERVED_THROUGHPUT:.4f}",
            "RPS",
        )

    page_header(
        "Configuration Comparison",
        "Current pilot observations and sustainability scores.",
    )

    optimization_df = PILOT_SUSTAINABILITY[
        [
            "Instance Type",
            "Mean Response (ms)",
            "Mean Throughput (RPS)",
            "Energy (kWh)",
            "Carbon (kgCO2e)",
            "Cost (USD)",
        ]
    ].copy()

    optimization_df["GCHI / GCHS"] = (
        optimization_df["Instance Type"]
        .map(GCHI_SCORES)
    )

    optimization_df["Performance Feasible"] = (
        optimization_df["Mean Throughput (RPS)"]
        >= MIN_ACCEPTABLE_THROUGHPUT
    )

    optimization_df = optimization_df[
        [
            "Instance Type",
            "GCHI / GCHS",
            "Mean Response (ms)",
            "Mean Throughput (RPS)",
            "Energy (kWh)",
            "Carbon (kgCO2e)",
            "Cost (USD)",
            "Performance Feasible",
        ]
    ]

    st.dataframe(
        optimization_df,
        width="stretch",
        hide_index=True,
    )

    page_header(
        "GCHI / GCHS Comparison",
        "Higher current score indicates the stronger sustainability-health position in the pilot.",
    )

    score_df = pd.DataFrame(
        {
            "Instance Type": ["t3.micro", "t3.small"],
            "GCHI / GCHS": [70, 75],
        }
    )

    fig = px.bar(
        score_df,
        x="Instance Type",
        y="GCHI / GCHS",
        text="GCHI / GCHS",
        labels={
            "GCHI / GCHS": "Sustainability Score",
        },
    )

    fig.update_traces(
        textposition="outside",
    )

    st.plotly_chart(
        chart_layout(fig, 390),
        width="stretch",
    )

    page_header(
        "Why t3.small?",
        "Evidence supporting the current EGROF recommendation.",
    )

    reasons = [
        "Highest current GCHI/GCHS score: 75/100.",
        "Lower observed mean response time than t3.micro.",
        "Satisfies the defined 85% performance floor.",
        "Lower estimated pilot energy and carbon than t3.micro.",
        "Demonstrates a performance–sustainability trade-off rather than performance-only selection.",
    ]

    for reason in reasons:
        st.markdown(f"✅ {reason}")

    st.markdown(
        """
        <div class="warning-card">
            <b>Cost interpretation</b><br><br>
            The t3.micro and t3.small pilot runs have different runtimes.
            Therefore, the observed cost difference should <strong>not</strong>
            be presented as a generalized percentage cost saving.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# PAGE 7 — DATA EXPLORER
# ============================================================

elif page == "📊 Data Explorer":

    page_header(
        "Data Explorer",
        "Inspect the actual CSV datasets used by the EGROF dashboard.",
    )

    dataset_name = st.selectbox(
        "Select Dataset",
        [
            "AWS Master Dataset",
            "Global SHAP",
            "Local SHAP",
            "AWS Sustainability",
        ],
    )

    dataset_map = {
        "AWS Master Dataset": (
            master,
            MASTER_FILE.name,
        ),
        "Global SHAP": (
            global_shap,
            GLOBAL_SHAP_FILE.name,
        ),
        "Local SHAP": (
            local_shap,
            LOCAL_SHAP_FILE.name,
        ),
        "AWS Sustainability": (
            aws_sustainability,
            AWS_SUSTAINABILITY_FILE.name,
        ),
    }

    selected_df, filename = dataset_map[dataset_name]

    if selected_df is None:
        st.warning(
            f"{filename} could not be loaded."
        )
    else:

        c1, c2 = st.columns(2)

        with c1:
            metric_card(
                "Rows",
                f"{len(selected_df):,}",
            )

        with c2:
            metric_card(
                "Columns",
                f"{len(selected_df.columns):,}",
            )

        st.markdown("")

        st.dataframe(
            selected_df,
            width="stretch",
            height=520,
        )

        csv_data = selected_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "⬇️ Download CSV",
            data=csv_data,
            file_name=filename,
            mime="text/csv",
        )


# ============================================================
# PAGE 8 — METHODOLOGY
# ============================================================

elif page == "ℹ️ Methodology":

    page_header(
        "EGROF Methodology",
        "Technical architecture and research methodology.",
    )

    methodology = [
        (
            "1. Observe",
            "AWS CloudWatch collects EC2 workload telemetry such as "
            "CPU, memory, disk, network traffic and throughput."
        ),
        (
            "2. Data Pipeline",
            "AWS Lambda transfers and organizes telemetry into Amazon S3 "
            "for downstream analysis."
        ),
        (
            "3. Predict",
            "Four regression models — Random Forest, XGBoost, Linear Regression "
            "and Decision Tree — are evaluated for response-time prediction "
            "using workload and resource-utilization features."
        ),
        (
            "4. Explain",
            "SHAP identifies global feature importance and row-specific "
            "feature contributions to model predictions."
        ),
        (
            "5. Measure",
            "EGROF estimates energy and carbon using a CCF-inspired power "
            "model, AWS PUE and a carbon-emission factor."
        ),
        (
            "6. Optimize",
            "Candidate configurations are evaluated against an 85% "
            "performance floor and sustainability indicators."
        ),
        (
            "7. Recommend",
            "EGROF produces an explainable resource recommendation based "
            "on the combined evidence."
        ),
    ]

    for title, description in methodology:
        st.markdown(
            f"""
            <div class="method-card">
                <b>{title}</b>
                <br><br>
                <span style="color:#697b76;">
                    {description}
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    page_header(
        "Final Research Contributions",
        "The three finalized EGROF contributions.",
    )

    contributions = [
        (
            "Unified Explainable Green Cloud Optimization Framework",
            "Integrates cloud telemetry, machine learning, SHAP, "
            "sustainability assessment and resource optimization."
        ),
        (
            "Green Cloud Health / Sustainability Index",
            "Provides a consolidated sustainability-health score "
            "for candidate resource configurations."
        ),
        (
            "Explainable Sustainability Recommendation Engine",
            "Converts performance, ML and sustainability evidence "
            "into an interpretable resource recommendation."
        ),
    ]

    for title, description in contributions:
        st.markdown(
            f"""
            <div class="info-card">
                <b>{title}</b>
                <br><br>
                <span style="color:#697b76;">
                    {description}
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    page_header(
        "Technology Stack",
        "Technologies used in the EGROF implementation.",
    )

    stack = pd.DataFrame(
        {
            "Layer": [
                "Cloud Monitoring",
                "Serverless Pipeline",
                "Cloud Storage",
                "Machine Learning",
                "Explainable AI",
                "Dashboard",
            ],
            "Technology": [
                "AWS CloudWatch",
                "AWS Lambda",
                "Amazon S3",
                "Python / Scikit-learn / XGBoost",
                "SHAP",
                "Streamlit / Pandas / Plotly",
            ],
        }
    )

    st.dataframe(
        stack,
        width="stretch",
        hide_index=True,
    )

    page_header(
        "Research Assumptions & Limitations",
        "Important points to state clearly during evaluation.",
    )

    assumptions = [
        "AWS telemetry is real pilot data rather than synthetic Colab-generated rows.",
        "Energy and carbon values are estimated pilot values, not direct physical measurements.",
        "Minimum power is assumed as 0.74 W and maximum power as 3.50 W.",
        "AWS PUE is assumed as 1.135.",
        "Carbon factor is assumed as 379 gCO₂e/kWh.",
        "The optimization performance floor is 85%.",
        "The current recommendation is based on the observed pilot configurations.",
        "The sustainability score is intended as a comparative EGROF decision metric, not a direct AWS provider certification.",
    ]

    for item in assumptions:
        st.markdown(f"• {item}")


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        EGROF — Explainable Green Resource Optimization Framework
        <br>
        Sustainable AWS Cloud • Machine Learning • Explainable AI
    </div>
    """,
    unsafe_allow_html=True,
)