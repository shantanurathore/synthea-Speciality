# Data quality in a synthetic ENT clinic

Nine points for designing analytics exercises · 2026-12-12

**Start with a question.** If a dashboard says more claims have an unknown denial reason, did the payer change how it responds, did the clinic change how it posts payments, or did the report lose information?

This guide preserves the research discussion and proposed exercises for the US ear, nose and throat (ENT) simulator. See [When clinic records disagree](data-quality.md) for the evidence review. No error rates have been chosen and no defects have been generated.

## 1. Which problems occur in real clinics?

| What the analyst sees | What the evidence supports | First check |
|---|---|---|
| Missing or unreachable email | Both occur in outreach studies | Was an address collected and was delivery attempted? |
| Incomplete demographics | Missingness can vary across groups | Does the source distinguish declined from uncollected? |
| Visit payer differs from enrollment | Discrepancies occur | Check coverage dates and payment choice |
| Insurance name missing | A reporting lookup failure is plausible | Compare payer ID with the dated payer directory |
| Denial reason missing | Required fields depend on the transaction | Compare remittance, posting and report |
| Apparently duplicate charges | Similar lines need context | Compare service, units, modifiers and corrections |
| Cash received but absent from a patient ledger | Automatic posting can fail | Match the deposit, remittance and posting |

A documented possibility tells us what to investigate. Estimating how often it happens in ENT requires separate evidence.

## 2. Patient demographics and marketing

An [older adult primary care study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9550308/) reported that 24.8% lacked an active email address on file. In the [Health eHeart recruitment study](https://www.jmir.org/2023/1/e51238/), 13,448 of 206,983 initial invitations bounced (6.5%). The studies measured different populations and outcomes. Neither percentage is a default for ENT.

Track three questions separately.

- **Eligibility.** Who qualifies for this campaign and has the appropriate communication permissions?
- **Completeness.** Among eligible patients, how many have an address available to the campaign system?
- **Deliverability.** Among attempted messages, how many bounced? A bounce alone cannot prove a typo.

A patient may decline email, staff may skip a required question, or an integration may drop an address already in the electronic medical record. Preserve those distinctions where observable. Simulate delivery without contacting anyone.

A [linked Census and health record study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12994837/) also found that missing race and ethnicity data varied across groups. Ask learners how excluding incomplete records changes the population represented in a dashboard.

## 3. Insurance and self-pay

[CMS describes circumstances in which insured patients pay directly](https://www.cms.gov/initiatives/your-patient-rights/medical-bill-rights/know-your-rights/without-insurance). An [Oregon study](https://pubmed.ncbi.nlm.nih.gov/30116701/) found strong but imperfect agreement between visit records and Medicaid enrollment.

Consider one patient who uses insurance for an ENT consultation and chooses to pay directly for hearing aids. A rule flagging every insured self-pay patient would misclassify that purchase.

Record coverage on the service date, what registration knew at that time, the patient's choice for that service and the payer actually billed. Compare the example with a missed policy, an expired policy submitted for billing and an incomplete registration awaiting verification. If the patient's choice is unavailable, leave the case unresolved.

## 4. Claim rejection, denial and missing reasons

Follow the claim from charge entry through [submission edits](https://www.cms.gov/medicare/coding-billing/electronic-billing/electronic-healthcare-claims), adjudication, remittance, posting and reporting. A rejected attempt may be corrected and resubmitted. Count it separately from an adjudicated denial. A zero payment can also reflect a deductible.

[CMS remittance guidance](https://www.cms.gov/medicare/coding-billing/electronic-billing/health-care-payment-remittance-advice) describes group codes for financial responsibility, claim adjustment reason codes (CARCs) and supplemental remittance advice remark codes (RARCs). Requirements vary. For example, [X12 CARC 16](https://x12.org/codes/claim-adjustment-reason-codes) requires a qualifying remark. Check the applicable code version and software configuration before assuming a manual posting screen accepts a blank reason.

**Worked example.** A payer includes CARC 16 and a qualifying remark on a service line. The billing system stores both. A report joins only to claim headers and displays “Unknown.” A different report retains the code but lacks its local category. Inspecting the service line and the mapping table distinguishes these failures.

Measure denied lines divided by adjudicated lines separately from uncategorized denied lines divided by denied lines. Count each line once. A broken category lookup can change the second percentage while the first stays steady.

## 5. Payments and revenue cycle discrepancies

[CMS explains how to match deposits and remittances](https://www.cms.gov/files/document/eft-and-era-payment-remittance-reassociation-basics.pdf). [Tebra documents automatic posting errors](https://helpme.tebra.com/Tebra_PM/Payments/01_Payment_Posting/Post_Electronic_Remittance_Advice_%28ERA%29_Payments_with_ERA_Errors) that require manual attention.

Suppose the bank receives $500 on Friday and the clinic posts $400 by month-end. The remaining $100 appears on Monday. Ask learners to reconcile both cutoffs and identify what was known on Friday. A posting delay can temporarily inflate apparent outstanding balances.

Other candidate exercises include partial payments, reversals, overpayments, unapplied credits and unmatched claims. Check dates and transaction history before labeling a discrepancy an error.

## 6. Proposed simulation design

Generate the underlying clinic events once. Model what registration, clinical, billing and reporting systems record at each step. Give each exercise three outputs.

| Output | Contents | Audience |
|---|---|---|
| Reference dataset | Underlying synthetic events and valid exceptions | Evaluator |
| Learner dataset | Records visible through the exercise cutoff | Analyst or model |
| Answer key | Affected IDs, cause, stage, timing, corrections and expected metric impact | Evaluator after analysis |

Keep the answer key out of training and dashboard inputs. Include cases where learners can reasonably conclude that the available evidence is insufficient.

## 7. Give irregularities a cause

These are hypotheses to investigate before implementation.

| Candidate cause | Pattern to look for |
|---|---|
| Registration workflow change | Missing demographics increase at one site |
| Clinic acquisition | Historical payer identifiers disagree |
| Delayed code table update | Unknown denial categories rise after a particular date |
| Policy renewal | Coverage discrepancies cluster near renewal |
| Integration outage | Records disappear for a bounded interval |
| Posting backlog | Unapplied cash grows near month-end |
| Historical migration | Older records lack newer fields |

For each scenario, identify the affected population, timing, preventive checks and recovery process. If a check blocks the error, preserve the rejected attempt and correction. Do not silently pass it through as a successful transaction.

## 8. Learning paths and assignments

| Level | Exercise | Evidence of success |
|---|---|---|
| Clean baseline | Build a dashboard from synthetic encounters and claims | Reconcile totals without multiplying service lines |
| Beginner | Investigate falling email reach | Separate missing addresses, opt-outs and bounces |
| Intermediate | Investigate an apparent increase in uninsured visits | Preserve legitimate self-pay cases |
| Advanced | Reconcile payments and explain unknown denial reasons | Locate the first point where records diverge |
| Expert | Build automated checks or an anomaly model | Measure false positives, missed defects and metric bias on unseen cases |

Ask learners to recommend a correction at the source and explain how they would verify it on the next run.

## 9. Project documentation and next steps

Keep the [evidence review](data-quality.md) alongside this guide. Record decisions in [progress.md](../../progress.md) and file changes in [changes.md](../../changes.md).

The proposed first exercise is the missing denial category in section 4. Before building it, choose a payer and practice software context, verify the posting rules and define expected counts. Compare a complete report with one missing the category mapping while holding the clinical events fixed. Use exploratory scenarios wherever ENT-specific frequencies remain unknown.
