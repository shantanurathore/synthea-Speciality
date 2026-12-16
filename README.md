# synthea-Speciality
An open-source synthetic specialty healthcare data generator built on Synthea, simulating clinical workflows, referrals, provider relationships, and healthcare operations for analytics, data engineering, and machine learning.

## First example • Hearing referrals

Follow twenty synthetic adults through one Massachusetts ENT clinic. Start with the [three patient walkthrough](docs/validation/first-run.md), open the generated clinic CSVs in `data/clean/`, then read the [table guide](docs/data-dictionary/clinic.md).

This is an exploratory teaching dataset. The workflow adds synthetic events to a separate clinic view. Synthea supplies demographics and patient identity. Its history remains intact. Hearing concerns, referring physicians and outcomes are assigned for teaching. Do not use the example proportions to estimate disease prevalence, clinic performance or reimbursement.

## Run locally

Use a POSIX shell, Git, JDK 17, Python 3.11+ with US time zone data and internet for the initial download and Gradle dependencies. Tested with Homebrew JDK 17 and Python 3.13. No third-party Python packages required. From the project root run each command in sequence.

```sh
./baseline.sh
python3 src/generate.py
python3 -m unittest discover -s tests -v
```

The first step fetches [Synthea at 0857400](https://github.com/synthetichealth/synthea/tree/0857400eacbbecc5a67c7d05740efa227d22db39) under upstream/synthea. The checkout retains the original [Apache 2.0 license](https://github.com/synthetichealth/synthea/blob/0857400eacbbecc5a67c7d05740efa227d22db39/LICENSE) and [NOTICE](https://github.com/synthetichealth/synthea/blob/0857400eacbbecc5a67c7d05740efa227d22db39/NOTICE). We have made no changes to Synthea. Generated data and the downloaded checkout stay outside version control.

The scripts replace generated CSVs in data/baseline/csv and data/clean. The tests use the supplied teaching configuration. Keep that configuration for the first lesson. Change the clinic seed to explore a different cohort, then restore 42 and regenerate before comparing examples.

## Walk through the code

1. [Baseline launcher](baseline.sh) supplies age, population, seeds, state and dates to the Java application. [Export settings](config/synthea.properties) select CSV and a ten-year history window. Synthea can retain earlier records linked to continuing care.
2. [How Synthea works](docs/architecture/first-run.md) follows the Java code from generation to export.
3. [Clinic configuration](config/ent_clinic.json) sets the exact number of examples per outcome. [Generator](src/generate.py) reads the baseline and writes tables. [Hearing workflow](src/specialties/ent/hearing.py) creates linked events.
4. [Tests](tests/test_ent.py) read CSVs back and check the relationships. [Research assumptions](docs/research/ent-discovery.md) explain where the model needs evidence.

Next, research referral conversion and wait times before expanding clinical services. Billing and [deliberate data quality exercises](docs/research/data-quality-guide.md) are deferred.

## Explore in PostgreSQL

Use PostgreSQL 16 with the psql client on your PATH. The database is independent of any warehouse. After generating both CSV sets, run the first command only for a new installation. Use a local PostgreSQL role with database creation privileges for setup. The loader uses local PostgreSQL authentication and accepts the standard PGUSER setting. It never stores a password.

```sh
createdb -h localhost -p 5432 synthea_speciality
python3 src/load_postgres.py
psql -X -h localhost -p 5432 -d synthea_speciality -f sql/patient_journeys.sql
```

The loader refreshes all 30 managed tables in one transaction. A successful reload replaces their contents, including manual edits. A failed import rolls back. Keep analytical work in separate views or tables. Do not use the managed schemas for other datasets.

Open [the four exercises](sql/patient_journeys.sql) in a SQL editor. Compare R03, R11 and R01 before joining the history in synthea_baseline. See [database and coding notes](docs/data-dictionary/postgres.md) for row counts and the optional local CPT mapping.

## Explore service charges and collections

The full loader also builds the rcm schema from completed ENT encounters. Read the [assumptions](docs/research/finance.md) and [scenario comparison](docs/validation/finance.md). For another financial draw on the same cohort, change the seed in config/finance.json and run `python3 src/load_postgres.py --finance-only`.

```sql
TABLE rcm.annual_summary;
SELECT * FROM rcm.balances WHERE open_balance > 0 ORDER BY open_balance DESC;
SELECT date_trunc('month', paid_on::timestamp) AS month, source, sum(amount)
FROM rcm.receipts GROUP BY 1, 2 ORDER BY 1, 2;
```
