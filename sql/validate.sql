DO $$
BEGIN
  IF EXISTS (
    SELECT 1 FROM ent.procedures p
    JOIN ent.orders o ON o.id=p.order_id
    JOIN ent.encounters v ON v.id=p.encounter_id
    JOIN ent.appointments a ON a.id=v.appointment_id
    WHERE o.episode_id<>a.episode_id OR p.test_type<>o.test_type
       OR o.ordered_at>p.performed_at OR v.start>p.performed_at
  ) THEN RAISE EXCEPTION 'Invalid procedure linkage or timing'; END IF;
  IF EXISTS (
    SELECT 1 FROM ent.appointments a
    WHERE (a.status='attended') <> EXISTS (
      SELECT FROM ent.encounters v WHERE v.appointment_id=a.id)
  ) THEN RAISE EXCEPTION 'Attendance does not match encounters'; END IF;
END $$;
SELECT count(*) AS tests, count(cpt_code) AS with_cpt FROM ent.procedures;
DO $$
BEGIN
  IF EXISTS (
    SELECT FROM ent.encounters v LEFT JOIN rcm.service_lines s ON v.id=s.encounter_id
    LEFT JOIN ent.procedures p ON p.encounter_id=v.id
    JOIN ent.appointments a ON a.id=v.appointment_id
    JOIN ent.episodes e ON e.id=a.episode_id
    JOIN ent.referrals r ON r.id=e.referral_id
    WHERE s.encounter_id IS NULL OR s.service_date<>(v.start AT TIME ZONE 'America/New_York')::date
       OR s.service IS DISTINCT FROM coalesce(p.test_type,v.kind)
       OR NOT EXISTS (SELECT FROM synthea_baseline.payer_transitions t
         JOIN synthea_baseline.payers b ON b.id::text=t.payer
         WHERE t.patient=r.patient_id AND t.start_date<=v.start AND (t.end_date IS NULL OR t.end_date>v.start)
           AND s.payer_id IS NOT DISTINCT FROM CASE WHEN b.name<>'NO_INSURANCE' THEN b.id END)
  ) THEN RAISE EXCEPTION 'Financial input mismatch. Run a full refresh with matching CSVs.'; END IF;
END $$;
TABLE rcm.annual_summary;
