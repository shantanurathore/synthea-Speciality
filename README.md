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
