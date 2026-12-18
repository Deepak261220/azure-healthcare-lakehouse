# Databricks notebook source - Bronze to Silver
# Prerequisite: Unity Catalog external locations (or a storage credential)
# for bronze/silver/gold on sthealthlake1331 must exist before running.
# No /mnt mounts are created in this workspace.
from pyspark.sql import functions as F

BRONZE = "abfss://bronze@sthealthlake1331.dfs.core.windows.net/healthcare/"
SILVER = "abfss://silver@sthealthlake1331.dfs.core.windows.net/patients_delta"

df = spark.read.format("csv").option("header", True).option("inferSchema", True).load(BRONZE)
clean = (df.dropDuplicates(["patient_id", "admission_date"])
           .filter(F.col("patient_id").isNotNull())
           .withColumn("admission_date", F.to_date("admission_date"))
           .withColumn("ingested_at", F.current_timestamp()))
# Data quality gate
assert clean.filter(F.col("patient_id").isNull()).count() == 0
clean.write.format("delta").mode("overwrite").save(SILVER)
print(f"Silver rows: {clean.count()}")
