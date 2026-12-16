# Exploring the first PostgreSQL dataset

Use database `synthea_speciality` on localhost port 5432. Always qualify tables by schema. Both schemas have a patients table.

| Schema | Contents | Join |
|---|---|---|
| synthea_baseline | 18 original CSVs, including 100 living patients and 6,583 encounters | patients.id = encounters.patient |
| ent | 11 clinic CSVs with 20 of those patients | patients.id = referrals.patient_id |

Patient UUIDs match across schemas. Providers, facilities, clinic orders and visits are simulated independently. Original claims describe baseline events only. Preserve code strings including leading zeroes. In the baseline, tables without unique source IDs use a generated row_id that can change between imports. For imaging studies there are 501 instances and 426 distinct study IDs.

## What the hearing tests mean

The generator now chooses three test variants for teaching. It uses the same variant for an order and its completed test. The distribution is arbitrary. No results, diagnoses, medical necessity or claim adjudications are inferred. All audiometry rows share [MeSH D001299](https://www.ncbi.nlm.nih.gov/mesh/68001299), a topic identifier. Baseline procedures retain their own system and code. Neither identifier supplies a CPT billing code.

For 2025 services, consult the [ASHA schedule](https://www.asha.org/siteassets/reimbursement/2025-medicare-fee-schedule-for-audiologists.pdf) and [audiology coding guidance](https://www.asha.org/practice/reimbursement/medicare/aud_coding_rules/). Accessed 2026-12-13. Distinguish air-only thresholds, air and bone thresholds, and a comprehensive assessment including speech reception thresholds and word recognition. Count a comprehensive test once. Do not add its component tests as separate procedures. Visit descriptions are original summaries. No office visit billing level has been inferred.

### Optional CPT mapping

See the [AMA licensing FAQ](https://www.ama-assn.org/practice-management/cpt/cpt-licensing-frequently-asked-questions-faqs). For authorized use only, supply a private data/cpt_2025.csv with header `test_type,cpt_code` and one row per supported test type (air_only, air_bone, comprehensive) from an authorized 2025 source. Run the loader again. PostgreSQL validates format and uniqueness only. The code choice requires separate review. The file remains outside version control. When absent or partially populated, unmatched ent.procedures.cpt_code values remain NULL. No mapping is applied to unperformed orders.

## Scale boundary

The 20-case cohort is a walkthrough. Scaling the existing one-slot-per-weekday schedule would create appointments beyond the observation window. Before a 10,000-patient run, decide how many are baseline adults versus specialty referrals, research site capacity and provider schedules, model pending demand at cutoff, and test new seeds for implausible staff or patient overlaps.
