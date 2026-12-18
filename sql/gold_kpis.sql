-- Gold KPIs (Databricks SQL / Spark SQL over Silver Delta table)
-- 1. Admissions, length of stay, and cost by month
SELECT date_trunc('month', admission_date) AS month,
       count(*) AS admissions,
       avg(length_of_stay_days) AS avg_length_of_stay,
       avg(total_cost) AS avg_cost,
       sum(total_cost) AS total_cost
FROM silver.patients
GROUP BY 1 ORDER BY 1;

-- 2. Cost and volume by diagnosis
SELECT diagnosis_code, diagnosis, department,
       count(*) AS admissions,
       avg(total_cost) AS avg_cost,
       avg(length_of_stay_days) AS avg_length_of_stay
FROM silver.patients
GROUP BY 1, 2, 3
ORDER BY admissions DESC;

-- 3. 30-day readmission rate by department
SELECT department,
       count(*) AS admissions,
       sum(CAST(readmitted_30d AS INT)) AS readmissions_30d,
       sum(CAST(readmitted_30d AS INT)) * 1.0 / count(*) AS readmission_rate
FROM silver.patients
GROUP BY 1
ORDER BY readmission_rate DESC;
