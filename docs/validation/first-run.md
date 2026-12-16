# First run • 2026-12-12

Reproduce with the [README commands](../../README.md). Upstream 0857400eacbbecc5a67c7d05740efa227d22db39, population and clinician seeds 42, Massachusetts ages 18–85, end and reference dates 2025-12-31, ten years requested. Clinic seed 42. Outcomes are fixed teaching cases.

A fresh setup in a temporary directory fetched the pinned source and reproduced all 11 clinic CSVs byte for byte. Two local runs produced byte-identical baseline patients.csv files. The baseline contained 100 living patients and 6,583 encounters. The five busiest wellness clinicians by distinct patients covered only 14 people together in the inspected sample. We therefore assigned five fictional external primary care physicians independently of the baseline provider file.

## Trace these three cases

Start in data/clean/referrals.csv. Follow referral_id to episodes, then episode_id to appointments and orders. Use appointment_id to find encounters.

| Referral | What you should find |
|---|---|
| R03 | PCP3 referred the patient on October 10. A03 on October 17 led to audiology at 09:00, P03 at 09:05 and ENT1 at 09:45. O03 links the test to PCP3. A03F led to a PA1 follow-up on October 31. E03 closed. |
| R11 | PCP1 referred the patient on October 22. A11 on October 29 was missed. O11 exists, but there is no encounter or procedure. E11 remains open. |
| R01 | The referral arrived December 31 at 10:00. E01 was still pending at cutoff. No booking or order exists. |

## Reconcile the totals

20 referrals = 12 returned + 4 completed follow-ups + 2 no-shows + 1 cancellation + 1 pending. There are 19 initial bookings plus 4 follow-up bookings. Sixteen attended initial bookings produce 32 encounters. Four follow-up visits bring that to 36. Each of 16 tests has two provider roles, yielding 32 role rows.

The three automated checks passed for table counts and keys, episode sequences and staff roles, and repeatable exports. A manual comparison found no baseline visit overlapping the first 90 minutes of any scheduled clinic slot. These checks cover this fixture only. Clinical realism, independent benchmarks, alternative seeds and payer behavior remain unvalidated.

## PostgreSQL check • 2026-12-13

Reused the baseline with the original seed and regenerated the clinic CSVs with procedure variants and encounter descriptions. Ran the README loader twice and tested a forced error before commit. The load checked each table against its CSV and the rollback left 20 referrals. All four Python tests passed. The journey query yielded five rows, including the two referrals without encounters. The 16 completed tests comprised five air-only, five air and bone, and six comprehensive examples. No CPT mapping supplied. No deliberate defects in the loaded data.
