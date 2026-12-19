# Azure Healthcare Lakehouse

End-to-end Azure data engineering project by Dharma Cheemakurthi.
Synthetic healthcare admissions data (no real PHI) flows through
Azure Data Factory into ADLS Gen2 Bronze, Databricks/PySpark Delta Lake
Silver and Gold layers, and a Power BI dashboard.

## Architecture
```
Sample CSV / public data
  -> ADF Copy Activity (parameterized, incremental, watermark)
  -> ADLS Gen2 Bronze (raw, partitioned by year/month)
  -> Databricks PySpark: cleanse, dedupe, schema enforcement
  -> Silver (Delta Lake) + data quality checks
  -> Gold KPI Delta tables (admissions, cost, readmissions)
  -> Power BI dashboard
```

## Status
Scaffold ready to run. No Azure subscription has been created for this yet.
Dharma already used the Azure free trial in India (one free account per person),
so the plan is pay-as-you-go with a $10 budget alert - see `docs/setup-checklist.md`.

## Build order
1. Read `docs/setup-checklist.md`; create subscription, budget alert, resource
   group, ADLS Gen2 (bronze/silver/gold), ADF, and Databricks (smallest
   single-node cluster, auto-terminate 15 minutes).
2. Generate or reuse sample data:
   `python3 src/generate_sample_data.py --rows 500 --output data/sample/admissions_sample.csv`
3. Build the ADF pipeline from `adf/pipeline-design.md` and land the CSV in Bronze.
4. Run notebooks in order: `01_bronze_to_silver.py`,
   `03_data_quality_checks.py`, `02_silver_to_gold.py`.
5. Verify Gold tables with `sql/gold_kpis.sql`.
6. Build the dashboard from `docs/power-bi-dashboard.md`; save screenshots to `docs/`.
7. Push to GitHub, then add resume bullets from `docs/resume-bullets.md`
   (only after it has really run).
8. Cleanup: terminate cluster, pause trigger, delete resource group when done.

## File map
- `src/generate_sample_data.py` - synthetic admissions data generator (no PHI)
- `data/sample/admissions_sample.csv` - generated sample (200 rows)
- `notebooks/01_bronze_to_silver.py` - Bronze CSV to Silver Delta
- `notebooks/03_data_quality_checks.py` - DQ gate before Gold
- `notebooks/02_silver_to_gold.py` - Silver to Gold KPI Delta tables
- `adf/pipeline-design.md` - parameterized Copy Activity, triggers, incremental load
- `sql/gold_kpis.sql` - Gold KPI queries
- `docs/setup-checklist.md` - subscription, $10 budget, resources, cleanup
- `docs/power-bi-dashboard.md` - dashboard visuals from Gold tables
- `docs/resume-bullets.md` - draft bullets, add only after building

## Built and verified - Dec 18, 2026
- Azure resources (South Central US): rg-healthcare-lakehouse, storage sthealthlake1331 (ADLS Gen2, bronze/silver/gold), ADF adf-healthcare-lakehouse, Databricks dbw-healthcare-lakehouse.
- ADF pipeline pl_copy_bronze_processed succeeded (24s).
- Databricks notebooks 01, 03, 02 succeeded: Silver 200 rows, all data quality checks passed, Gold tables admissions_by_month (12), cost_by_diagnosis (8), readmission_by_department (6), kpi_summary (1).
- KPI summary: 200 admissions, 88 unique patients, avg length of stay 4.7 days, avg cost $17,356.72, readmission rate 12.5%.
- Cluster terminated after run. Synthetic data only, no real patient data.
