# ENT financial simulation • First teaching scenario

The question is how much of each performed service has been collected by the cutoff. This is an exploratory example. Prices, probabilities, share and delays below are invented for exercises. They have no observed ENT denominator. Exclude these figures from benchmarking, financial reporting and margin calculations.

## How a service becomes a balance

1. Each completed ENT encounter produces one line. An audiogram is the audiology encounter's charge, so it appears once. The illustrative fees in config/finance.json are $80, $120 and $180 by test, $250 for a consultation and $140 for follow-up. An order alone generates no charge.
2. Read the patient's active primary payer at the encounter time. Fail on missing or overlapping coverage. NO_INSURANCE becomes self-pay. No secondary coordination, individual contract schedules or regional pricing.
3. Estimate the contractual reduction on insured lines at service time. The shared config/rcm.properties selects none, fixed or random. The [pinned upstream random strategy](https://github.com/synthetichealth/synthea/blob/0857400eacbbecc5a67c7d05740efa227d22db39/src/main/java/org/mitre/synthea/world/agents/behaviors/payeradjustment/PayerAdjustmentRandom.java) gives an eligible line a 50% chance of drawing a uniform 0–10% reduction at our setting. That averages about 2.5% of eligible gross charges before rounding. Python mirrors this rule independently. The upstream comparison uses Java directly.
4. Each service year gets two reproducible uniform draws, 6–14% for initial insurance denial probability and 65–90% for the chance a patient pays their full share. Each service makes independent draws against those probabilities. Seed, service year, encounter ID and event type control the draws. Changing cohort size affects the sample, with no artificial volume penalty. The present clinic only spans 2025.
5. Insured decisions occur 7–28 calendar days after service. Pending lines have no decision at cutoff. An approved line gets 80% of the adjusted charge on the decision date. A denied line stays open without payments. There are no appeals, final losses or write-offs. For successful patient payments, the remaining amount arrives 5–75 days after approval or self-pay service. Open amounts include delays and unresolved balances. No bank reconciliation is implied.

## Reading the metrics

- rcm.annual_summary groups by service year. Divide collections through cutoff by gross or adjusted charges. Divide denied lines by decided insurance lines only. A tiny sample can reach 0% or 100%. Never force a target by editing outcomes.
- rcm.receipts groups actual simulated payments by their payment dates. Sum amount by month for cash timing. rcm.balances gives service-level detail. Charges equal adjustments plus collections plus open balances, to the cent.
- Adjusted charges are not recognized revenue. A pending denial is not a second deduction. [KFF's Marketplace study](https://www.kff.org/private-insurance/claims-denials-and-appeals-in-aca-marketplace-plans-in-2023/) excludes certain initially denied claims later paid. Its population and endpoint differ from this experiment. Sources consulted 2026-12-13.

## Compare without moving the patients

Change the financial seed in config/finance.json and run `python3 src/load_postgres.py --finance-only`. This replaces the financial snapshot from the current CSVs. Save comparisons before reloading. Restore seed 42 for the walkthrough. Use a full load after any clinical changes.

For the independent native comparison run `./compare_adjustments.sh` after baseline setup. It writes only to data/adjustment_trial for generated records. Avoid comparing patients one to one because the upstream configuration changes random draws during lifetime simulation.
