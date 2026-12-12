# When clinic records disagree

US outpatient ENT discovery note · Sources accessed 2026-12-11

The learning goal is to determine what happened, what the analyst can know at a given date and how the difference affects a metric. This review establishes possible mechanisms. No defect rates have been selected. The studies below cover other settings and populations. None is an ENT calibration sample.

See the [nine-point data quality guide](data-quality-guide.md) for worked examples and learner exercises.

## Evidence and limits

| Question | Evidence | Implication for a learner |
|---|---|---|
| Can email outreach fail? | An [older adult primary care study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9550308/) reported missing active email addresses. In the [2023 Health eHeart recruitment study](https://www.jmir.org/2023/1/e51238/), 13,448 of 206,983 initial invitations bounced (6.5%). Follow-up delivery differed. | Separate permission, address availability, attempted delivery and bounce. A bounce alone cannot establish a typo. Use simulated delivery only. |
| Can demographics be incomplete? | A [linked Census and EHR study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12994837/) found race and ethnicity missingness varied across groups. | Compare outreach reach with and without incomplete records. Preserve declined, unknown and uncollected states when distinguishable. Never infer an individual's identity. |
| Can an insured patient self-pay? | [CMS](https://www.cms.gov/initiatives/your-patient-rights/medical-bill-rights/know-your-rights/without-insurance) describes choosing to pay directly. A [2018 Oregon study](https://pubmed.ncbi.nlm.nih.gov/30116701/) found strong but imperfect agreement between visit payer and Medicaid enrollment in 2013–14 community health centers. | Separate dated coverage, what registration knew, patient choice for the service and payer actually billed. Enrollment alone cannot establish a billing error. |
| Can a claim lack insurance details? | [Medicare front-end edits](https://www.cms.gov/medicare/coding-billing/electronic-billing/electronic-healthcare-claims) can reject submissions. [Tebra documents subscriber lookup failures](https://helpme.tebra.com/Tebra_PM/Claim_Rejections/Claim_Rejection_Codes/Acknowledgement%2F%2FReturned_as_unprocessable_%28BCBS%2F%2FUHC%2F%2FAetna%29). | Identify the missing field and stage. A blank report label could reflect a failed payer lookup. That hypothesis needs a mapping audit. Do not assume an accepted transaction omitted mandatory data. |
| Are conflicting charges necessarily duplicates? | [Medicare procedure edits](https://www.cms.gov/medicare/coding-billing/national-correct-coding-initiative-ncci-edits/medicare-ncci-procedure-procedure-ptp-edits) evaluate code combinations under applicable rules. | Compare service IDs, units, dates, modifiers and correction history before deduplicating. A payment edit alone cannot establish erroneous care or duplicate entry. |
| Can cash arrive without a posted payment? | [CMS explains matching payment and remittance](https://www.cms.gov/files/document/eft-and-era-payment-remittance-reassociation-basics.pdf). [Tebra documents unmatched claims and manual posting](https://helpme.tebra.com/Tebra_PM/Payments/01_Payment_Posting/Post_Electronic_Remittance_Advice_%28ERA%29_Payments_with_ERA_Errors). | Reconcile bank receipt, remittance and ledger at a common cutoff. Separate unapplied cash from unpaid claims. |

## Test case for a missing denial reason

1. **Submission.** The clinic submits a claim. Track rejected attempts and corrected resubmissions separately. A front-end rejection never enters the adjudicated denial denominator.
2. **Adjudication.** The payer reports its decision. [CMS remittance guidance](https://www.cms.gov/medicare/coding-billing/electronic-billing/health-care-payment-remittance-advice) describes adjustment group codes, claim adjustment reason codes (CARCs) and supplemental remark codes (RARCs). Adjustments can occur at line or claim level. A deductible can leave zero payer payment without a denial.
3. **Code checks.** For standard claim or service adjustments, expect a reason. Check conditional requirements against the version in effect. For example, [X12 CARC 16](https://x12.org/codes/claim-adjustment-reason-codes) requires a qualifying remark. A blank RARC alone is insufficient to flag every adjustment. Keep a malformed inbound record in an exception scenario until the receiver's behavior is established.
4. **Posting.** [PCC documents configurable posting exceptions](https://learn.pcc.com/help/post-manual-insurance-payments/). This does not establish whether a given manual screen permits saving a blank reason. Verify product, version and configuration before simulating that behavior.
5. **Reporting.** Proposed exercise only. A service line has a valid reason, but a report reads only claim headers. Another exercise retains the code and omits its local category. Inspect the raw line and mapping version to distinguish the failures. Neither is evidence of a payer omission.

## Proposed evaluation

Keep a private-to-the-exercise synthetic answer key with event IDs, timestamps, source stage, rule, expected consequence and correction time. Give learners only the records available by the cutoff. Include valid lookalikes and cases where evidence is insufficient. Score false positives, missed defects and metric bias against the answer key. Hold back the answer key from model training.

For a first exercise, compare distinct denied adjudicated lines divided by all adjudicated lines with the share of denied lines lacking a mapped reason. Count each line once even with multiple adjustments. A broken classification should change the second measure while the underlying decision stays fixed.

Before implementation, select the payer and practice software context, verify edit behavior, and seek ENT-specific denominators. If prevalence remains unknown, publish sensitivity scenarios labeled exploratory. No faults have been injected.
