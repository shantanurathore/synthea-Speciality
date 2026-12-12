"""Build the teaching CSVs without changing the Synthea export."""
import csv
import json
from pathlib import Path
from specialties.ent.hearing import simulate

ROOT = Path(__file__).resolve().parents[1]


def generate(output):
    config = json.loads((ROOT / "config/ent_clinic.json").read_text())
    with (ROOT / "data/baseline/csv/patients.csv").open(newline="") as source:
        patients = list(csv.DictReader(source))
    if len(patients) != 100 or any(p["DEATHDATE"] for p in patients):
        raise ValueError("Run ./baseline.sh first and check the 100 living patients")
    tables = simulate(patients, config)
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (output / (name+".csv")).open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    return tables


if __name__ == "__main__":
    for table, rows in generate(ROOT / "data/clean").items():
        print(table, len(rows))
