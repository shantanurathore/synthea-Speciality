# Progress

Newest session first. See changes.md for file changes.

## 2026-12-15 · PostgreSQL and financial simulation release

**Done**
- Reviewed the pending changes and reran all eight tests. All passed.

**Decisions**
- Keep generated data local so readers can recreate it from the published scripts.

**Learned**
- The test suite checks the financial scenarios without reloading the database.

**Next**
- Inspect the ENT and financial tables in PostgreSQL.

## 2026-12-13 · Financial simulation

**Done**
- Compared native adjustments with the baseline. Loaded ENT charges, payments, denials and balances into PostgreSQL and checked three financial seeds.

**Decisions**
- Isolate financial draws to preserve clinical histories and avoid detailed fee schedules.

**Learned**
- Native random adjustments changed the population and still left no aggregate unpaid balance. An open denial should stay visible until resolved.

**Next**
- Compare receipts by payment month with charges by service month and research realistic timing before scaling.

## 2026-12-13 · PostgreSQL walkthrough

**Done**
- Loaded 18 baseline and 11 ENT tables. Verified three journeys in SQL and tested a failed refresh. Added descriptions, three hearing test variants and optional local CPT import.

**Decisions**
- Keep 20 referrals while the clinic offers one initial slot per weekday. Larger cohorts need realistic capacity and wait times.
- Leave CPT values empty pending an authorized source so the repository stays reusable.

**Learned**
- A study can contain multiple images. The export had 501 instances for 426 study IDs.

**Next**
- Walk through the SQL exercises and research staffing and scheduling for a larger cohort.

## 2026-12-12 · First GitHub push

**Done**
- Published the generator, tests and documentation in commit 6390b23. Verified the remote main branch and three passing tests.

**Decisions**
- Preserve the original README introduction and keep generated files local so readers can reproduce the example from source.

**Learned**
- The existing repository already had an initial commit, so the project builds on that history.

**Next**
- Walk through R03, R11 and R01 before tuning the clinic assumptions.

---

## 2026-12-12 · First clean ENT cohort

**Done**
- Generated 100 living patients from pinned Synthea source. Added a standalone hearing workflow with 20 referrals and 11 CSV tables.
- Checked three patient journeys, repeated the simulation and documented the [first run](docs/validation/first-run.md). All three tests passed.

**Decisions**
- Keep clinic events separate so the original patient history can be studied and reused.
- Use five synthetic referrers because the five busiest baseline wellness providers covered only 14 distinct patients in the inspected sample.

**Learned**
- One coordinated booking can lead to two encounters. A missed booking can leave a valid order with no test.

**Next**
- Review R03, R11 and R01 together. Find US benchmarks for wait times and referral outcomes before tuning the examples.

---

## 2026-12-12 · Data quality reference

**Done**
- Saved the nine-point [data quality guide](docs/research/data-quality-guide.md) and linked it to the evidence review.

**Decisions**
- Keep the teaching examples in a separate guide so readers can revisit them alongside the research.

**Learned**
- A missing category can change a denial breakdown while leaving the underlying denial rate unchanged.

**Next**
- Define the ENT setting and verify the proposed denial exercise against posting rules.

## 2026-12-11 · Data quality research

**Done**
- Reviewed US evidence on contact data, insurance, charges, denials and posting exceptions. Recorded sources and candidate exercises in docs/research/data-quality.md.

**Decisions**
- Keep proposed defects separate from documented workflows so learners can identify legitimate exceptions and avoid false positives.

**Learned**
- Coverage and payment choice can differ. A missing reporting category can coexist with a valid payer reason.

**Next**
- Define the ENT practice context and verify posting rules and prevalence before selecting scenarios.

---

## 2026-12-11 · Standalone project kickoff

**Done**
- Established the project scope, research priorities, validation process and release expectations in AGENTS.md. Started the change log.

**Decisions**
- Keep this project independent of the warehouse so anyone can reproduce it from public upstream source.
- Start with ENT and research workflows before coding so generated records can be compared with evidence.
- Analyze and refine each dataset before expanding scope so unrealistic relationships surface early.

**Learned**
- An allowed workflow gives us a possible event sequence. Estimating how often it occurs requires separate evidence.

**Next**
- Write an ENT discovery brief defining the clinic setting and population. Map hearing referrals as a first candidate and identify benchmarks for conversion, wait times and service mix.

---

## 2026-12-11 · ENT simulation feasibility

**Done**
- Inspected Synthea aa0772fb5 in the adjacent warehouse project, checked 998,403 claims and reviewed published hearing clinic workflows.

**Decisions**
- Recommend a separate specialty package around Synthea so patient histories stay reusable and clinic events can be tested independently.

**Learned**
- All referring provider IDs were empty. Every supervising provider ID matched the provider ID. The CSV exporter explains both patterns.

**Next**
- Prototype hearing referrals with separate appointments, orders, services and staff roles. Validate completed and incomplete episodes before expanding.
