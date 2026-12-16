# Financial checks • 2026-12-13

Upstream 0857400eacbbecc5a67c7d05740efa227d22db39, 100 Massachusetts adults, patient and clinician seeds 42, end 2025-12-31. Commands from the project root:

```sh
./baseline.sh
./compare_adjustments.sh
python3 src/generate.py
python3 src/load_postgres.py
python3 -m unittest discover -s tests -v
psql -h localhost -d synthea_speciality -c 'TABLE rcm.annual_summary'
```

Prior baseline charges and payments were both $15,427,366.28. With native random adjustments, 42,516 charges totaled $17,657,327.39. The 10,498 adjustments totaled $310,278.88 and 50,117 payments totaled $17,347,048.51. Every remaining dollar was paid in aggregate. Only 75 patient IDs overlapped, so this comparison establishes behavior rather than a causal change in revenue.

The ENT simulation reused the original 20 referrals and 36 completed encounters. Varying only the finance seed yielded these results through December 31, 2025.

| Seed | Gross USD | Adjustments USD | Collections USD | Initially denied / decided |
|---|---:|---:|---:|---:|
| 42 | 6640 | 143.88 | 4893.80 | 1 / 30 |
| 43 | 6640 | 146.11 | 5493.11 | 2 / 30 |
| 44 | 6640 | 104.50 | 5093.65 | 1 / 30 |

Seed 42 was retained in PostgreSQL. Six self-pay services were excluded from the denial denominator. Open balances total $1,602.32, including $226.83 on the denied line. Receipts sum to collections. Both load modes and eight tests passed. Annual variation was tested with another year in code. Multi-year cohorts and comparison with independent clinic benchmarks remain outstanding.
