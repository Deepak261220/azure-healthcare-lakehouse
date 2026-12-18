# Databricks notebook source - data quality checks for Silver
# Prerequisite: Unity Catalog external locations (or a storage credential)
# for bronze/silver/gold on sthealthlake1331 must exist before running.
# No /mnt mounts are created in this workspace.
"""Reusable DQ checks. Run after 01_bronze_to_silver, before 02_silver_to_gold.
Fails loudly (AssertionError) so a bad load never reaches Gold/Power BI.
"""
from pyspark.sql import functions as F

SILVER = "abfss://silver@sthealthlake1331.dfs.core.windows.net/patients_delta"
REQUIRED_COLUMNS = ["admission_id", "patient_id", "admission_date", "diagnosis_code",
                    "department", "length_of_stay_days", "total_cost"]


def check(df, name, bad_condition):
    bad = df.filter(bad_condition).count()
    print(f"{name}: {bad} bad rows")
    assert bad == 0, f"Data quality check failed: {name} ({bad} bad rows)"


def run_checks(df):
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    assert not missing, f"Missing columns: {missing}"
    assert df.count() > 0, "Silver table is empty"
    check(df, "null patient_id", F.col("patient_id").isNull())
    check(df, "null admission_id", F.col("admission_id").isNull())
    check(df, "negative length_of_stay", F.col("length_of_stay_days") < 0)
    check(df, "non-positive cost", F.col("total_cost") <= 0)
    check(df, "discharge before admission", F.col("discharge_date") < F.col("admission_date"))
    dupes = df.count() - df.dropDuplicates(["admission_id"]).count()
    print(f"duplicate admission_id rows: {dupes}")
    assert dupes == 0, "Duplicate admission_id values in Silver"
    print("All data quality checks passed.")


if __name__ == "__main__" or True:
    silver = spark.read.format("delta").load(SILVER)  # noqa: F821
    run_checks(silver)
