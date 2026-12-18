# Databricks notebook source - Silver to Gold KPI Delta tables
# Prerequisite: Unity Catalog external locations (or a storage credential)
# for bronze/silver/gold on sthealthlake1331 must exist before running.
# No /mnt mounts are created in this workspace.
from pyspark.sql import functions as F

SILVER = "abfss://silver@sthealthlake1331.dfs.core.windows.net/patients_delta"
GOLD = "abfss://gold@sthealthlake1331.dfs.core.windows.net"

silver = spark.read.format("delta").load(SILVER)  # noqa: F821 - spark provided by Databricks

admissions_by_month = (
    silver.groupBy(F.date_trunc("month", "admission_date").alias("month"))
    .agg(F.count("*").alias("admissions"),
         F.avg("length_of_stay_days").alias("avg_length_of_stay"),
         F.avg("total_cost").alias("avg_cost"),
         F.sum("total_cost").alias("total_cost"))
    .orderBy("month")
)

cost_by_diagnosis = (
    silver.groupBy("diagnosis_code", "diagnosis", "department")
    .agg(F.count("*").alias("admissions"),
         F.avg("total_cost").alias("avg_cost"),
         F.avg("length_of_stay_days").alias("avg_length_of_stay"))
    .orderBy(F.desc("admissions"))
)

readmission_by_department = (
    silver.groupBy("department")
    .agg(F.count("*").alias("admissions"),
         F.sum(F.col("readmitted_30d").cast("int")).alias("readmissions_30d"))
    .withColumn("readmission_rate", F.col("readmissions_30d") / F.col("admissions"))
    .orderBy(F.desc("readmission_rate"))
)

kpi_summary = silver.agg(
    F.count("*").alias("total_admissions"),
    F.countDistinct("patient_id").alias("unique_patients"),
    F.avg("length_of_stay_days").alias("avg_length_of_stay"),
    F.avg("total_cost").alias("avg_cost"),
    (F.sum(F.col("readmitted_30d").cast("int")) / F.count("*")).alias("readmission_rate"),
)

for name, frame in [
    ("admissions_by_month", admissions_by_month),
    ("cost_by_diagnosis", cost_by_diagnosis),
    ("readmission_by_department", readmission_by_department),
    ("kpi_summary", kpi_summary),
]:
    (frame.write.format("delta").mode("overwrite")
     .option("overwriteSchema", "true").save(f"{GOLD}/{name}"))
    print(name, frame.count())
