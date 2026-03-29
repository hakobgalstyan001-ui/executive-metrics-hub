# Executive Metrics Hub 📊

> **Single source of truth for growth and funnel KPIs** — an end-to-end analytics stack combining dbt data models with an interactive Streamlit dashboard.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)
![dbt](https://img.shields.io/badge/dbt-1.8-FF694B?style=flat-square&logo=dbt&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.22-3F4F75?style=flat-square&logo=plotly&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-PostgreSQL-336791?style=flat-square&logo=postgresql&logoColor=white)

---

## Overview

This project consolidates growth, funnel, and retention metrics into one unified analytics layer. It is structured as a production-grade data stack with:

- **dbt models** — staging and mart layers transforming raw event data into clean KPI tables
- **Streamlit dashboard** — four interactive views covering growth, funnel conversion, cohort retention, and channel ROI
- **Synthetic data generator** — reproducible sample data mimicking a real SaaS event schema

---

## Dashboard Views

| View | Description |
|---|---|
| **Growth Overview** | Revenue, MRR, ARR, WoW growth rate, cumulative trends |
| **Funnel Analysis** | Stage-by-stage conversion rates with weekly trend lines |
| **Cohort Retention** | Heatmap and curves for 6-week rolling cohort analysis |
| **Channel Performance** | CAC, CVR, ROI by acquisition channel |

---

## Project Structure

```
executive-metrics-hub/
├── dashboard/
│   └── app.py                  # Streamlit application (4 views)
├── dbt_project/
│   ├── dbt_project.yml
│   ├── models/
│   │   ├── staging/
│   │   │   ├── stg_orders.sql   # Cleans + standardises orders
│   │   │   ├── stg_users.sql    # Enriches users with lifecycle stage
│   │   │   └── stg_events.sql   # Normalises event stream + funnel mapping
│   │   └── marts/
│   │       ├── fct_revenue.sql  # Daily revenue, MRR, ARR, WoW growth
│   │       ├── fct_funnel.sql   # Weekly funnel by channel + conversion rates
│   │       └── dim_cohorts.sql  # Cohort retention matrix
│   ├── macros/
│   │   └── kpis.sql             # Reusable KPI macros
│   └── models/schema.yml        # Column-level docs + dbt tests
├── data/
│   └── generate_data.py         # Synthetic data generator (15K users, 120K events)
└── requirements.txt
```

---

## Data Model

```
raw.orders ──┐
raw.users  ──┼──► staging ──► marts ──► Dashboard
raw.events ──┘

Staging layer  →  views  (no storage cost, always fresh)
Mart layer     →  tables (scheduled refresh, query-optimised)
```

### Key mart tables

**`fct_revenue`** — daily revenue by channel and plan type
- `gross_revenue`, `mrr_contribution`, `arr_contribution`
- `rolling_30d_revenue`, `wow_growth_pct`

**`fct_funnel`** — weekly funnel aggregations
- `signup_to_activation_rate`, `activation_to_trial_rate`, `trial_to_paid_rate`
- `overall_conversion_rate`, `paid_users_wow_delta`

**`dim_cohorts`** — cohort retention at week granularity
- `cohort_week`, `weeks_since_signup`, `retention_pct`

---

## Quick Start

### 1. Clone & install

```bash
git clone https://github.com/hakobgalstyan/executive-metrics-hub.git
cd executive-metrics-hub
pip install -r requirements.txt
```

### 2. Generate sample data

```bash
python data/generate_data.py
# → writes users.csv, orders.csv, events.csv to /data
```

### 3. Run the dashboard

```bash
streamlit run dashboard/app.py
# → opens http://localhost:8501
```

### 4. (Optional) Run dbt models against PostgreSQL

```bash
cd dbt_project
# Configure profiles.yml with your warehouse credentials
dbt debug
dbt run
dbt test
dbt docs generate && dbt docs serve
```

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Transformation | **dbt + SQL** | Staging → mart model pipeline |
| Warehouse | **PostgreSQL** | Local dev; swappable for BigQuery / Snowflake |
| Dashboard | **Streamlit** | Interactive 4-view analytics UI |
| Visualisation | **Plotly** | Charts, heatmaps, funnel, gauges |
| Data gen | **NumPy / Pandas** | Reproducible synthetic event data |

---

## dbt Tests

```bash
dbt test
# Runs: unique, not_null, accepted_values on all staging + mart models
```

All models include column-level documentation in `schema.yml` suitable for `dbt docs`.

---

## Author

**Hakob Galstyan** · Data Scientist · Based in Armenia · Open to remote collaboration

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat-square&logo=linkedin)](https://linkedin.com/in/hakobgalstyan)
[![Kaggle](https://img.shields.io/badge/Kaggle-Profile-20BEFF?style=flat-square&logo=kaggle)](https://kaggle.com/hakobgalstyan)
[![Email](https://img.shields.io/badge/Email-hakobgalstyan001%40gmail.com-EA4335?style=flat-square&logo=gmail)](mailto:hakobgalstyan001@gmail.com)

---

*Part of my data science portfolio — [hakobgalstyan.dev](https://hakobgalstyan.dev)*
