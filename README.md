# 📊 Corporate Data Pipeline & BI Dashboard

An automated ETL (Extract, Transform, Load) pipeline designed to aggregate, clean, and standardize raw corporate operations data. The pipeline processes fragmented data exports, standardizes them using **Pandas**, stores them in a centralized **SQLite** relational database, and connects to a **PowerBI** dashboard for executive KPI tracking.

---

## ✨ Features

- **Automated Data Sanitization:** Handles missing values, standardizes date formats, and normalizes categorical text data automatically.
- **Relational Storage:** Migrates flat-file data (CSV/Excel) into a structured SQLite database for faster query performance and data integrity.
- **BI Integration Ready:** Schema is optimized for PowerBI's DirectQuery/Import modes, allowing for seamless dashboard updates.
- **Scalable Architecture:** Modular Python design allows for easy integration with cloud data sources (e.g., SharePoint lists or AWS S3) in future iterations.

---

## 🏗️ Architecture Flow

```text
Raw Data (SharePoint/Local CSV)
│
▼
data_cleaning.py ──── pandas (Drop nulls, Datetime conversion)
                 ──── string normalization (strip, lowercase)
                 ──── derived metrics generation
│
▼
sqlite_ingestion ──── sqlite3 (Schema creation, Type mapping)
                 ──── DataFrame.to_sql()
│
▼
corporate_metrics.db ─── (Centralized Relational Database)
│
▼
PowerBI Dashboard ────── (KPI Visualizations, Trend Analysis)
