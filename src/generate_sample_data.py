"""Generate synthetic healthcare admissions data. No real PHI.

Usage:
    python3 src/generate_sample_data.py --rows 500 --output data/sample/admissions_sample.csv
"""
import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

DIAGNOSES = [
    ("I10", "Hypertension", "Cardiology"),
    ("E11", "Type 2 Diabetes", "Endocrinology"),
    ("J18", "Pneumonia", "Pulmonology"),
    ("K35", "Appendicitis", "General Surgery"),
    ("M17", "Knee Osteoarthritis", "Orthopedics"),
    ("I50", "Heart Failure", "Cardiology"),
    ("N39", "Urinary Tract Infection", "Nephrology"),
    ("S72", "Hip Fracture", "Orthopedics"),
]
HOSPITALS = ["City General", "North Medical Center", "Riverbend Hospital", "Lakeside Clinic"]
PAYERS = ["Medicare", "Medicaid", "Private Insurance", "Self Pay"]
FIELDS = ["admission_id", "patient_id", "admission_date", "discharge_date", "age",
          "gender", "diagnosis_code", "diagnosis", "department", "hospital",
          "length_of_stay_days", "total_cost", "readmitted_30d", "payer"]


def generate(rows: int, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    start = date(2025, 1, 1)
    records = []
    for i in range(1, rows + 1):
        code, diagnosis, department = rng.choice(DIAGNOSES)
        admission = start + timedelta(days=rng.randint(0, 364))
        los = max(1, int(rng.gauss(5, 3)))
        age = min(95, max(1, int(rng.gauss(55, 20))))
        base_cost = {"Cardiology": 14000, "Orthopedics": 16000}.get(department, 8000)
        cost = round(base_cost + los * rng.uniform(600, 1400) + rng.uniform(-500, 1500), 2)
        records.append({
            "admission_id": f"ADM{i:06d}",
            "patient_id": f"PAT{rng.randint(1, max(10, rows // 2)):05d}",
            "admission_date": admission.isoformat(),
            "discharge_date": (admission + timedelta(days=los)).isoformat(),
            "age": age,
            "gender": rng.choice(["Male", "Female"]),
            "diagnosis_code": code,
            "diagnosis": diagnosis,
            "department": department,
            "hospital": rng.choice(HOSPITALS),
            "length_of_stay_days": los,
            "total_cost": max(500.0, cost),
            "readmitted_30d": rng.random() < 0.12,
            "payer": rng.choice(PAYERS),
        })
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=500)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="data/sample/admissions_sample.csv")
    args = parser.parse_args()
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    records = generate(args.rows, args.seed)
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)
    print(f"Wrote {len(records)} synthetic rows to {out}")


if __name__ == "__main__":
    main()
