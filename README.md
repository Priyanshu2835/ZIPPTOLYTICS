\# 🌙 ZIPPTOLYTICS — Night Owl Intelligence Platform



**A Data-Driven Investigation of Quick-Commerce Night Operations, Profitability, and Customer Growth**



ZIPPTOLYTICS is an analytics platform designed to investigate the operational and financial performance of quick-commerce deliveries during nighttime hours. It combines data cleaning, SQL analytics, statistical experimentation, and an interactive Streamlit dashboard to help business stakeholders identify profitability gaps and growth opportunities.



\---



\## 📌 Project Overview



Quick-commerce platforms operate around the clock, but nighttime delivery economics can differ significantly from daytime operations.



ZIPPTOLYTICS investigates whether nighttime operations create sustainable business value by analyzing:



\- Order demand and revenue contribution.

\- Delivery costs and order-level profitability.

\- City-level operational performance.

\- Customer retention and repeat behavior.

\- Refund patterns and data quality.

\- The impact of a free-delivery experiment on customer ordering behavior.



**Analysis period:** 28 September – 22 November 2026

**Night definition:** 00:00–04:00 IST

**Cities analyzed:** Bengaluru, Mumbai, Gurugram, and Hyderabad.



\---



\## 🎯 Key Business Findings



The analysis highlights several important findings:



| Metric | Finding |

|---|---:|

| Delivered orders | 173,726 |

| Net GMV | ₹95,121,024 |

| Night orders | 29,343 |

| Night order share | 16.89% |

| Night contribution per order | -₹24.36 |

| Day contribution per order | ₹94.88 |

| Night average order value | ₹475.08 |

| Day average order value | ₹575.30 |

| Customer repeat rate | 85.72% |



\### Key Insights



**1. Nighttime profitability challenge**



Nighttime orders generate negative average contribution of ₹24.36 per order, compared with positive contribution of ₹94.88 during daytime operations.



**2. City-level profitability differences**



Nighttime contribution per order varies considerably across cities:



\- Hyderabad: -₹54.67

\- Gurugram: -₹53.49

\- Mumbai: -₹12.34

\- Bengaluru: -₹4.69



**3. Customer retention opportunity**



The observed repeat-customer rate is 85.72%, indicating substantial repeat engagement among the analyzed customer base.



**4. Free-delivery experiment**



The treatment group recorded approximately 14.85% higher nighttime orders per assigned user than the control group.



The estimated lift is statistically significant under the analysis methodology. This result should be interpreted alongside the experiment's assignment and measurement assumptions.



**5. Operational performance**



Nighttime on-time delivery performance is 80.31%, compared with 66.58% during daytime operations. Higher on-time performance does not necessarily imply stronger nighttime profitability.



\---



\## 📊 Interactive Dashboard



The Streamlit dashboard contains four analytical sections:



\### 1. Executive Overview

\- Delivered orders and net GMV.

\- Nighttime order share.

\- Day versus night performance.

\- Contribution per order.

\- Key business insights.



\### 2. City Intelligence

\- City-level order performance.

\- Nighttime profitability comparison.

\- Operational performance across cities.

\- Identification of cities requiring cost optimization.



\### 3. Customer \& Growth

\- Customer repeat behavior.

\- Nighttime customer activity.

\- Refund comparisons.

\- Free-delivery experiment analysis.



\### 4. Data Quality

\- Raw data volume.

\- Exact duplicate records.

\- Repeated order IDs.

\- Timestamp standardization.

\- Cleaning and refund reconciliation checks.



\---



\## 🛠️ Technology Stack



| Area | Technologies |

|---|---|

| Programming | Python |

| Data Processing | Pandas, NumPy |

| Database | SQLite |

| Analytics | SQL |

| Visualization | Plotly |

| Dashboard | Streamlit |

| Statistical Analysis | Python |

| Version Control | Git, GitHub |



\---



\## 🗂️ Project Structure



```text

ZIPPTOLYTICS/

│

├── dashboard/

│   └── app.py

│

├── data/

│   └── processed/

│       ├── data\_quality\_report.json

│       └── zippto\_deploy.db

│

├── sql/

│   ├── 01\_data\_quality.sql

│   ├── 02\_business\_metrics.sql

│   ├── 03\_profitability.sql

│   ├── 04\_customer\_retention.sql

│   ├── 05\_raw\_data\_audit.sql

│   └── 06\_experiment\_analysis.sql

│

├── src/

│   ├── \_\_init\_\_.py

│   ├── create\_deploy\_db.py

│   ├── data\_cleaning.py

│   ├── database.py

│   ├── load\_raw\_audit.py

│   ├── run\_sql.py

│   └── verify\_database.py

│

├── audit\_duplicates.py

├── audit\_refunds.py

├── audit\_refunds\_v2.py

├── inspect\_dataset.py

├── profile\_orders.py

├── validate\_cleaning.py

│

├── requirements.txt

├── .gitignore

└── README.md

```



The deployment database and data quality report are included so the dashboard can run without requiring the original raw dataset.



\---



\## ⚙️ Installation \& Execution



\### Prerequisites



\- Python 3.10 or later.

\- Git.

\- pip.



\### 1. Clone the repository



```bash

git clone YOUR\_GITHUB\_REPOSITORY\_URL

cd ZIPPTOLYTICS

```



\### 2. Create a virtual environment



**Windows:**



```bash

python -m venv .venv

.venv\\Scripts\\activate

```



**Linux / macOS:**



```bash

python3 -m venv .venv

source .venv/bin/activate

```



\### 3. Install dependencies



```bash

pip install -r requirements.txt

```



\### 4. Run the dashboard



```bash

streamlit run dashboard/app.py

```



The application will open in your browser. If it does not open automatically, visit:



```text

http://localhost:8501

```



\---



\## 🧹 Data Quality \& Preparation



The project includes a dedicated data-cleaning and validation workflow.



Key checks include:



\- Exact duplicate raw-record detection.

\- Repeated order-ID identification.

\- Test-order exclusion.

\- Timestamp standardization to IST.

\- Delivered-order deduplication.

\- Refund transaction deduplication.

\- Refund-to-order reconciliation.

\- Final database validation.



\### Data Quality Summary



| Check | Result |

|---|---:|

| Raw order rows | 340,249 |

| Exact duplicate raw rows | 1,133 |

| UTC timestamp rows | 102,224 |

| Test rows excluded | 917 |

| Delivered duplicate rows removed | 3,461 |

| Cleaned delivered orders | 316,981 |

| Refund duplicate rows removed | 123 |

| Cleaned refund transactions | 10,005 |

| Unmatched refunds | 0 |



The data quality report is available at:



`data/processed/data\_quality\_report.json`



\---



\## 📈 Analytical Methodology



The project uses a combination of SQL and Python to answer business questions.



**Profitability analysis**



Evaluates order-level contribution by accounting for relevant revenue and delivery-related costs.



**Customer analysis**



Examines repeat behavior and customer activity across the analysis period.



**City analysis**



Compares nighttime economics and operational indicators across the four cities.



**Experiment analysis**



Compares nighttime order frequency between control and treatment groups using assigned-user denominators, relative lift, confidence intervals, and statistical significance testing.



**Data validation**



Uses raw-data audits, deduplication checks, and reconciliation to improve analytical reliability.



\---



\## ⚠️ Important Notes \& Limitations



\- The dashboard uses the prepared deployment database.

\- Original raw source files are not included in this repository.

\- The reported business metrics are based on the specified analysis period and definitions.

\- Experiment results depend on assignment integrity, exposure assumptions, and the statistical methodology used.

\- Observational comparisons should not automatically be interpreted as causal relationships.

\- Negative contribution indicates that the modeled order-level economics are unfavorable under the project's cost and revenue definitions.



\---



\## 🚀 Project Objective



ZIPPTOLYTICS aims to transform raw quick-commerce operational data into actionable business intelligence.



The platform helps stakeholders identify unprofitable operating windows, compare city-level performance, understand customer behavior, and evaluate growth initiatives using data-driven evidence.



**ZIPPTOLYTICS | Night Owl Intelligence Platform**
