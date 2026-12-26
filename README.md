# 🌙 ZIPPTOLYTICS
## Night Owl Intelligence Platform
### Quick-Commerce Profitability, Operations & Customer Growth Analytics

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Framework-Streamlit-FF4B4B)](https://streamlit.io/)
[![Database](https://img.shields.io/badge/Database-SQLite-003B57)](https://www.sqlite.org/)
[![Analytics](https://img.shields.io/badge/Analytics-Pandas%20%7C%20NumPy-150458)](https://pandas.pydata.org/)
[![Visualization](https://img.shields.io/badge/Visualization-Plotly-3F4F75)](https://plotly.com/)
[![Status](https://img.shields.io/badge/Status-Completed-success)]()

**ZIPPTOLYTICS** is an end-to-end business intelligence and analytics platform designed to investigate the profitability, operational efficiency, and customer growth potential of nighttime quick-commerce operations.

The platform transforms raw transactional data into actionable business insights through data engineering, SQL analytics, statistical experimentation, financial analysis, and an interactive executive dashboard.

It is built around a critical business question:

> **Is nighttime quick-commerce growth actually creating sustainable business value, or is increased order volume coming at the expense of profitability?**

---

## 🔗 Application & Repository

| Resource | Link |
|---|---|
| **Live Dashboard** | [🌙 Launch ZIPPTOLYTICS](https://zipptolytics-night-owl.streamlit.app/) |
| **GitHub Repository** | [Priyanshu2835/ZIPPTOLYTICS](https://github.com/Priyanshu2835/ZIPPTOLYTICS) |
| **Executive Report** | [View Project Report](reports/ZIPPTOLYTICSReport.pdf) |
| **Technology Stack** | Python, SQL, Streamlit, Pandas, Plotly |

### 🚀 Explore the Live Application

**[https://zipptolytics-night-owl.streamlit.app/](https://zipptolytics-night-owl.streamlit.app/)**

---

## 📌 1. Project Overview

Quick-commerce platforms operate throughout the day and night, but their operational economics can vary significantly across different time periods.

Nighttime operations may involve different delivery costs, customer demand patterns, order values, and operational constraints.

ZIPPTOLYTICS investigates these differences using transactional, customer, operational, and experimental data.

### Analysis Scope

| Parameter | Description |
|---|---|
| Analysis Period | 28 September – 22 November 2026 |
| Nighttime Definition | 00:00–04:00 IST |
| Cities | Bengaluru, Mumbai, Gurugram, Hyderabad |
| Primary Focus | Nighttime profitability and operational efficiency |
| Secondary Focus | Customer retention and growth experimentation |
| Analytical Approach | SQL, Python, statistical analysis |
| Dashboard Framework | Streamlit |

### Core Business Objectives

1. Evaluate the financial sustainability of nighttime operations.
2. Identify cities with unfavorable nighttime contribution economics.
3. Understand customer retention and repeat-order behavior.
4. Evaluate the effectiveness of free-delivery incentives.
5. Investigate operational efficiency and delivery performance.
6. Establish data quality and reconciliation reliability.
7. Translate analytical findings into actionable business recommendations.

---

## 📊 2. Executive Business Performance

The analysis provides an overview of the platform's order volume, revenue generation, and operational performance.

### Key Performance Indicators

| Metric | Result |
|---|---:|
| Delivered Orders | 173,726 |
| Net GMV | ₹95,121,024 |
| Nighttime Orders | 29,343 |
| Nighttime Order Share | 16.89% |
| Night Contribution / Order | -₹24.36 |
| Day Contribution / Order | ₹94.88 |
| Night Average Order Value | ₹475.08 |
| Day Average Order Value | ₹575.30 |
| Customer Repeat Rate | 85.72% |

### Key Financial Observation

Nighttime orders account for 16.89% of delivered orders, but their average contribution is negative.

The difference between daytime and nighttime contribution per order is:

**₹119.24 per order.**

This indicates a significant difference in the modeled unit economics of nighttime and daytime operations.

The findings suggest that increasing nighttime order volume alone may not create sustainable financial value without addressing delivery costs, pricing, incentives, and operational efficiency.

---

## 🔍 3. Major Business Insights

### 3.1 Nighttime Profitability Challenge

Nighttime operations demonstrate unfavorable average contribution economics.

| Performance Metric | Night | Day |
|---|---:|---:|
| Contribution per Order | -₹24.36 | ₹94.88 |
| Average Order Value | ₹475.08 | ₹575.30 |
| On-Time Delivery | 80.31% | 66.58% |

**Business Interpretation:**

Nighttime operations generate lower order values and substantially weaker contribution per order.

Interestingly, nighttime on-time delivery performance is higher than daytime performance.

This demonstrates that operational punctuality and financial profitability are different dimensions of business performance.

**Strategic implication:** Management should investigate nighttime delivery economics instead of assuming that better delivery performance automatically translates into stronger profitability.

### 3.2 City-Level Profitability Intelligence

Nighttime contribution varies considerably across the four analyzed cities.

| City | Night Contribution / Order |
|---|---:|
| Hyderabad | -₹54.67 |
| Gurugram | -₹53.49 |
| Mumbai | -₹12.34 |
| Bengaluru | -₹4.69 |

**Business Interpretation:**

- Hyderabad and Gurugram demonstrate the largest nighttime contribution challenges.
- Mumbai performs better than the other two cities but still records negative contribution.
- Bengaluru has the least unfavorable nighttime contribution among the analyzed cities.

**Strategic implication:**

A uniform nighttime operating strategy may not be appropriate.

Management should prioritize city-specific cost optimization, delivery resource allocation, incentive evaluation, and demand management.

### 3.3 Customer Retention Opportunity

The observed customer repeat rate is **85.72%**.

This indicates substantial repeat engagement among the analyzed customer base.

**Business Interpretation:**

Customer retention provides an opportunity to improve long-term business value through targeted engagement and personalized growth initiatives.

However, repeat engagement should be evaluated alongside contribution margin rather than treated as a profitability measure by itself.

### 3.4 Free-Delivery Experiment

The project evaluates a free-delivery experiment using assigned-user denominators.

The treatment group recorded approximately **14.85% higher nighttime orders per assigned user** compared with the control group.

The analysis incorporates:

- Control and treatment group comparisons.
- Orders per assigned user.
- Relative lift calculation.
- Confidence intervals.
- Statistical significance testing.

**Business Interpretation:**

The observed result suggests that free delivery may encourage additional nighttime ordering activity.

However, an increase in order frequency does not necessarily indicate an improvement in profitability.

The financial impact of additional orders must be evaluated against delivery costs and the economics of the incentive.

**Strategic implication:**

Growth incentives should be assessed using incremental contribution and profitability, not order volume alone.

### 3.5 Operational Performance

Nighttime on-time delivery performance is 80.31%, compared with 66.58% during daytime operations.

This highlights an important distinction between operational performance and financial performance.

The business should investigate whether nighttime delivery operations can maintain service quality while improving unit economics.

---

## 📈 4. Interactive Executive Dashboard

ZIPPTOLYTICS includes an interactive Streamlit dashboard organized into four analytical sections.

### Module 1: Executive Overview

Provides a consolidated view of business performance.

Key capabilities:
- Delivered orders and net GMV.
- Nighttime order share.
- Day versus night comparisons.
- Contribution per order.
- Average order value analysis.
- Executive-level business insights.

### Module 2: City Intelligence

Evaluates performance across Bengaluru, Mumbai, Gurugram, and Hyderabad.

Key capabilities:
- City-level order performance.
- Nighttime contribution comparisons.
- Operational performance analysis.
- Identification of cities with profitability challenges.
- Geographic performance comparisons.

### Module 3: Customer & Growth

Investigates customer behavior and growth opportunities.

Key capabilities:
- Customer repeat behavior.
- Nighttime customer activity.
- Refund comparisons.
- Control versus treatment experiment analysis.
- Relative lift and statistical significance.
- Customer growth insights.

### Module 4: Data Quality

Provides transparency into the underlying data preparation process.

Key capabilities:
- Raw data volume monitoring.
- Exact duplicate detection.
- Repeated order ID identification.
- Timestamp standardization.
- Cleaning validation.
- Refund reconciliation checks.

---

## 🧹 5. Data Engineering & Quality Assurance

Reliable business intelligence depends on reliable underlying data.

ZIPPTOLYTICS implements a structured data preparation and validation workflow to improve the consistency of analytical results.

### Data Quality Summary

| Data Quality Check | Result |
|---|---:|
| Raw Order Rows | 340,249 |
| Exact Duplicate Raw Rows | 1,133 |
| UTC Timestamp Rows | 102,224 |
| Test Rows Excluded | 917 |
| Delivered Duplicate Rows Removed | 3,461 |
| Cleaned Delivered Orders | 316,981 |
| Refund Duplicate Rows Removed | 123 |
| Cleaned Refund Transactions | 10,005 |
| Unmatched Refunds | 0 |

### Data Processing Workflow

1. **Raw Data Inspection:** Examine source datasets, schema, data types, and record distributions.

2. **Data Profiling:** Identify missing values, duplicate records, inconsistent timestamps, and potential anomalies.

3. **Duplicate Auditing:** Detect exact duplicate records and repeated order identifiers.

4. **Data Cleaning:** Exclude test records and apply appropriate deduplication rules.

5. **Timestamp Standardization:** Standardize timestamps to Indian Standard Time (IST).

6. **Refund Processing:** Deduplicate refund transactions and reconcile refunds against corresponding orders.

7. **Database Preparation:** Store the cleaned analytical datasets in SQLite.

8. **Validation:** Execute independent validation checks to verify the resulting database and analytical datasets.

The deployment database and data quality report are included in the repository, allowing the dashboard to run without the original raw source files.

---

## 🧪 6. Statistical Experimentation

An important component of ZIPPTOLYTICS is evaluating whether a free-delivery incentive influences nighttime customer ordering behavior.

### Experiment Objective

Determine whether offering free delivery increases nighttime order frequency among assigned users.

### Analytical Methodology

The experiment analysis includes:

- Control and treatment group identification.
- Assigned-user denominator validation.
- Nighttime order frequency calculation.
- Treatment-versus-control comparison.
- Relative percentage lift.
- Confidence interval estimation.
- Statistical significance testing.

### Primary Business Metric

**Nighttime Orders per Assigned User**

This metric helps account for differences in group sizes and provides a more appropriate comparison than simply comparing total order counts.

### Observed Result

The treatment group recorded approximately 14.85% higher nighttime orders per assigned user than the control group.

The result is statistically significant under the implemented analytical methodology.

### Business Consideration

Statistical significance does not automatically establish financial success.

Before scaling the incentive, management should evaluate:

- Incremental delivery expenditure.
- Additional order contribution.
- Incentive-related costs.
- Customer retention impact.
- Long-term contribution economics.

---

## 🏗️ 7. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Manipulation | Pandas, NumPy |
| Database | SQLite |
| Query Language | SQL |
| Data Visualization | Plotly |
| Dashboard Development | Streamlit |
| Statistical Analysis | Python |
| Version Control | Git, GitHub |

### Why These Technologies?

- **Python:** Data processing, validation, statistical analysis, and application development.
- **Pandas & NumPy:** Efficient data manipulation and numerical computation.
- **SQL:** Business metric calculation, aggregation, and analytical querying.
- **SQLite:** Lightweight and portable analytical database.
- **Plotly:** Interactive business visualizations.
- **Streamlit:** Interactive executive dashboard development.
- **Git & GitHub:** Version control and project management.

---

## 📂 8. Repository Structure

```text
ZIPPTOLYTICS/
│
├── dashboard/
│   └── app.py
│
├── data/
│   └── processed/
│       ├── data_quality_report.json
│       └── zippto_deploy.db
│
├── sql/
│   ├── 01_data_quality.sql
│   ├── 02_business_metrics.sql
│   ├── 03_profitability.sql
│   ├── 04_customer_retention.sql
│   ├── 05_raw_data_audit.sql
│   └── 06_experiment_analysis.sql
│
├── src/
│   ├── __init__.py
│   ├── create_deploy_db.py
│   ├── data_cleaning.py
│   ├── database.py
│   ├── load_raw_audit.py
│   ├── run_sql.py
│   └── verify_database.py
│
├── audit_duplicates.py
├── audit_refunds.py
├── audit_refunds_v2.py
├── inspect_dataset.py
├── profile_orders.py
├── validate_cleaning.py
│
├── reports/
│   └── ZIPPTOLYTICSReport.pdf
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ 9. Installation & Execution

### Prerequisites

- Python 3.10 or later.
- Git.
- pip package manager.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Priyanshu2835/ZIPPTOLYTICS.git

cd ZIPPTOLYTICS
```

### Step 2: Create a Virtual Environment

**Windows:**

```bash
python -m venv .venv

.venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv .venv

source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Launch the Dashboard

```bash
streamlit run dashboard/app.py
```

### Step 5: Access the Application

Open the following address in your browser:

```text
http://localhost:8501
```

The dashboard uses the prepared deployment database included in the repository.

---

## 💡 10. Strategic Business Recommendations

Based on the analytical findings, the following recommendations emerge:

| Business Area | Recommendation |
|---|---|
| Nighttime Profitability | Optimize nighttime delivery costs and contribution margins. |
| City Operations | Prioritize Hyderabad and Gurugram for profitability improvement. |
| Bengaluru Operations | Investigate opportunities to improve already less-negative nighttime contribution. |
| Customer Growth | Focus on retention and profitable repeat purchasing. |
| Free-Delivery Strategy | Evaluate incremental contribution before expanding incentives. |
| Operational Efficiency | Maintain delivery performance while improving unit economics. |
| Business Monitoring | Track contribution per order alongside GMV and order volume. |

### Central Business Recommendation

**Shift the nighttime growth strategy from order-volume maximization toward contribution-led growth.**

The objective should be to increase sustainable customer demand without allowing delivery costs and incentives to erode financial performance.

---

## ⚠️ 11. Assumptions & Limitations

- The analysis covers the specified period of 28 September to 22 November 2026.
- Nighttime is defined as 00:00–04:00 IST.
- Original raw source datasets are not included in the public repository.
- The dashboard operates using the prepared deployment database.
- Reported metrics depend on the implemented business definitions and data-cleaning methodology.
- Experiment results depend on assignment integrity, exposure assumptions, and statistical methodology.
- Observational comparisons should not automatically be interpreted as causal relationships.
- Negative contribution reflects unfavorable modeled order-level economics under the project's revenue and cost definitions.

These limitations should be considered when translating analytical results into operational decisions.

---

## 🚀 12. Project Outcome

ZIPPTOLYTICS demonstrates an end-to-end analytics workflow that combines:

- Data engineering and data quality validation.
- SQL-based business intelligence.
- Financial and profitability analysis.
- Customer retention analytics.
- Statistical experiment evaluation.
- Interactive executive dashboard development.
- Business recommendations supported by analytical findings.

The platform demonstrates how raw transactional data can be transformed into meaningful financial and operational intelligence.

**The ultimate objective is not simply to understand how many orders a business generates, but to determine whether those orders create sustainable business value.**

---

## 👨‍💻 Author

**Priyanshu Kumar**

B.Tech – Computer Science and Engineering (Data Science)

Lovely Professional University

- GitHub: [@Priyanshu2835](https://github.com/Priyanshu2835)

---

<p align="center">

### 🌙 ZIPPTOLYTICS
**Night Owl Intelligence Platform**

*Turning Quick-Commerce Data into Profitable Business Decisions.*

</p>
