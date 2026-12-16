"""Transactional local CSV import via psql. No third-party Python dependencies."""
import argparse
import csv
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = "synthea_speciality"
BASE = """patients organizations providers payers encounters allergies careplans claims
claims_transactions conditions devices imaging_studies immunizations medications observations
payer_transitions procedures supplies""".split()
CLINIC = """organizations locations providers patients referrals episodes appointments
orders encounters procedures service_providers""".split()


def baseline_column(table, name):
    if name == 'id' and table == 'imaging_studies':
        return 'uuid NOT NULL'
    if name == 'id':
        return 'uuid PRIMARY KEY'
    if name in ('patient', 'patientid'):
        return 'uuid NOT NULL REFERENCES synthea_baseline.patients'
    if name == 'encounter':
        return 'uuid REFERENCES synthea_baseline.encounters'
    if name == 'claimid':
        return 'uuid REFERENCES synthea_baseline.claims'
    if name in ('birthdate','deathdate') or (
            table in ('allergies','careplans','conditions','devices','supplies')
            and name in ('date','start','stop')):
        return 'date'
    if name in ('start','stop','date','start_date','end_date','fromdate','todate',
                'currentillnessdate','servicedate','lastbilleddate1','lastbilleddate2','lastbilleddatep'):
        return 'timestamptz'
    if name in ('lat','lon','amount','base_cost','base_encounter_cost','total_claim_cost',
                'payer_coverage','totalcost','unitamount','payments','adjustments','transfers',
                'outstanding','healthcare_expenses','healthcare_coverage','income','revenue'):
        return 'numeric'
    return 'text'


def build_sql(finance_only=False):
    from finance import generate_finance
    generate_finance()
    sql = ["BEGIN;", "SET LOCAL lock_timeout='5s';", "SET LOCAL timezone='UTC';"]
    sql.append("""DO $$ BEGIN
        IF current_database() <> 'synthea_speciality' THEN
            RAISE EXCEPTION 'Unexpected database';
        END IF;
    END $$;""")
    copies, tables = [], []
    sources = [] if finance_only else [('synthea_baseline','baseline/csv',BASE), ('ent','clean',CLINIC)]
    sources.append(('rcm','finance',['service_lines']))
    for schema, directory, names in sources:
        sql.append(f"CREATE SCHEMA IF NOT EXISTS {schema};")
        if schema == 'rcm':
            sql.append((ROOT/'sql/finance.sql').read_text())
        if schema == 'ent':
            sql.append((ROOT/'sql/clinic.sql').read_text())
        for name in names:
            path = Path('data') / directory / (name+'.csv')
            with (ROOT/path).open(newline='') as stream:
                reader = csv.reader(stream)
                cols = [c.lower() for c in next(reader)]
                count = sum(1 for row in reader if row)
            if not all(re.fullmatch('[a-z][a-z0-9_]*', c) for c in cols):
                raise ValueError(f'Unexpected header in {path}')
            table = f'{schema}.{name}'
            tables.append(table)
            if schema == 'synthea_baseline':
                fields = [f'"{c}" {baseline_column(name,c)}' for c in cols]
                if 'id' not in cols or name == 'imaging_studies':
                    fields.append('row_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY')
                sql.append(f"CREATE TABLE IF NOT EXISTS {table} ({','.join(fields)});")
            columns = ','.join(f'"{c}"' for c in cols)
            copies.append(f"\\copy {table} ({columns}) FROM '{path}' CSV HEADER")
            copies.append(f"""DO $$ BEGIN IF (SELECT count(*) FROM {table}) <> {count}
              THEN RAISE EXCEPTION 'Count mismatch in {table}'; END IF; END $$;""")
    sql.append("TRUNCATE "+", ".join(tables)+" RESTART IDENTITY;")
    sql.extend(copies)
    if not finance_only and (ROOT/'data/cpt_2025.csv').exists():
        sql.extend(["""CREATE TEMP TABLE mapping (
          test_type text PRIMARY KEY CHECK(test_type IN ('air_only','air_bone','comprehensive')),
          cpt_code text NOT NULL UNIQUE CHECK(cpt_code ~ '^[0-9]{5}$')) ON COMMIT DROP;""",
          r"\copy mapping FROM 'data/cpt_2025.csv' CSV HEADER MATCH",
          """UPDATE ent.procedures p SET cpt_code=m.cpt_code FROM mapping m
             WHERE p.test_type=m.test_type AND EXTRACT(year FROM p.performed_at)=2025;"""])
    sql.extend([(ROOT/'sql/validate.sql').read_text(), 'COMMIT;'])
    return '\n'.join(sql)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--finance-only', action='store_true')
    args = parser.parse_args()
    subprocess.run(['psql','-X','-w','-h','localhost','-p','5432','-d',DB,'-v','ON_ERROR_STOP=1'],
                   input=build_sql(args.finance_only), text=True, cwd=ROOT, check=True)
