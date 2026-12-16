CREATE TABLE IF NOT EXISTS rcm.service_lines (
  encounter_id text PRIMARY KEY REFERENCES ent.encounters,
  service text NOT NULL, service_date date NOT NULL, as_of date NOT NULL CHECK(as_of >= service_date),
  payer_id uuid REFERENCES synthea_baseline.payers,
  gross_charge numeric(12,2) NOT NULL CHECK(gross_charge > 0),
  contractual_adjustment numeric(12,2) NOT NULL CHECK(contractual_adjustment BETWEEN 0 AND gross_charge),
  decision_status text NOT NULL CHECK(decision_status IN ('self_pay','approved','pending','denied_open')),
  decision_date date CHECK(decision_date BETWEEN service_date AND as_of),
  insurer_paid numeric(12,2) NOT NULL CHECK(insurer_paid >= 0),
  insurer_paid_on date CHECK(insurer_paid_on BETWEEN decision_date AND as_of),
  patient_paid numeric(12,2) NOT NULL CHECK(patient_paid >= 0),
  patient_paid_on date CHECK(patient_paid_on BETWEEN coalesce(decision_date,service_date) AND as_of),
  annual_denial_probability numeric NOT NULL CHECK(annual_denial_probability BETWEEN 0 AND 1),
  annual_patient_payment_probability numeric NOT NULL CHECK(annual_patient_payment_probability BETWEEN 0 AND 1),
  CHECK((decision_status='self_pay') = (payer_id IS NULL)),
  CHECK(payer_id IS NOT NULL OR contractual_adjustment=0),
  CHECK((decision_status IN ('approved','denied_open')) = (decision_date IS NOT NULL)),
  CHECK((insurer_paid>0) = (insurer_paid_on IS NOT NULL)),
  CHECK((patient_paid>0) = (patient_paid_on IS NOT NULL)),
  CHECK(decision_status='approved' OR insurer_paid=0),
  CHECK(decision_status IN ('approved','self_pay') OR patient_paid=0),
  CHECK(insurer_paid+patient_paid+contractual_adjustment <= gross_charge)
);

CREATE OR REPLACE VIEW rcm.balances AS
SELECT *, gross_charge-contractual_adjustment AS adjusted_charge,
       insurer_paid+patient_paid AS collected,
       gross_charge-contractual_adjustment-insurer_paid-patient_paid AS open_balance
FROM rcm.service_lines;

CREATE OR REPLACE VIEW rcm.annual_summary AS
SELECT extract(year FROM service_date)::int AS service_year, as_of,
  count(*) AS service_lines, sum(gross_charge) AS charges,
  sum(contractual_adjustment) AS adjustments, sum(adjusted_charge) AS adjusted_charges,
  sum(collected) AS collections, sum(open_balance) AS open_balance,
  count(*) FILTER (WHERE decision_status='denied_open') AS denied,
  count(decision_date) AS decided,
  round(100.0*count(*) FILTER (WHERE decision_status='denied_open')/nullif(count(decision_date),0),2) AS initial_denial_pct,
  round(100*sum(collected)/nullif(sum(gross_charge),0),2) AS gross_collection_pct,
  round(100*sum(collected)/nullif(sum(adjusted_charge),0),2) AS adjusted_collection_pct
FROM rcm.balances GROUP BY 1,2;

CREATE OR REPLACE VIEW rcm.receipts AS
SELECT encounter_id, insurer_paid_on AS paid_on, 'insurer' AS source, insurer_paid AS amount
FROM rcm.service_lines WHERE insurer_paid>0
UNION ALL
SELECT encounter_id, patient_paid_on, 'patient', patient_paid
FROM rcm.service_lines WHERE patient_paid>0;
