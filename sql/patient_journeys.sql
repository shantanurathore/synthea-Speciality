-- Connect to synthea_speciality. Run each statement separately in your SQL editor.
SET TIME ZONE 'America/New_York';

-- 1. Which patients came into the referral pipeline? Who sent them?
SELECT r.id AS referral, p.first, p.last, r.received_at, r.referring_id,
       e.id AS episode, e.outcome, e.status
FROM ent.referrals r
JOIN ent.patients p ON p.id=r.patient_id
LEFT JOIN ent.episodes e ON e.referral_id=r.id
WHERE r.id IN ('R03','R11','R01')
ORDER BY r.id;

-- 2. Compare appointments with actual visits. What would an INNER JOIN hide?
SELECT r.id AS referral, e.id AS episode, a.id AS booking, a.status,
       a.scheduled_at, v.id AS encounter, v.start, v.clinician_id, v.description
FROM ent.referrals r
LEFT JOIN ent.episodes e ON e.referral_id=r.id
LEFT JOIN ent.appointments a ON a.episode_id=e.id
LEFT JOIN ent.encounters v ON v.appointment_id=a.id
WHERE r.id IN ('R03','R11','R01')
ORDER BY r.id, a.scheduled_at, v.start;

-- 3. Which tests were ordered but never performed? Keep R01 as a comparison.
SELECT e.referral_id, o.id AS test_order, o.ordering_id, o.test_type,
       p.id AS performed_test, p.performed_at, p.description, p.cpt_code,
       sp.provider_id AS rendered_by
FROM ent.episodes e
LEFT JOIN ent.orders o ON o.episode_id=e.id
LEFT JOIN ent.procedures p ON p.order_id=o.id
LEFT JOIN ent.service_providers sp ON sp.procedure_id=p.id AND sp.role='rendering'
WHERE e.referral_id IN ('R03','R11','R01')
ORDER BY e.referral_id;

-- 4. Find the original history by patient ID. These are baseline visits only.
SELECT r.id AS referral, b.start, b.encounterclass, b.description
FROM ent.referrals r
JOIN synthea_baseline.encounters b ON b.patient=r.patient_id
WHERE r.id='R03' AND b.start < r.received_at
ORDER BY b.start DESC LIMIT 5;
