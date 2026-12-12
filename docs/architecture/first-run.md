# From simulation to a clinic record

Read these files under upstream/synthea/src/main in order.

| Layer | File | Question |
|---|---|---|
| Command line | java/App.java | Which arguments choose the dates and population? |
| Simulation | java/org/mitre/synthea/engine/Generator.java | How does the generator advance a person's history? |
| Disease modules | resources/modules/sinusitis.json | How do states and transitions describe a condition? |
| Events | java/org/mitre/synthea/engine/State.java | Where do encounters and procedures start? |
| Patient record | java/org/mitre/synthea/world/concepts/HealthRecord.java | How are events stored with an encounter? |
| CSV | java/org/mitre/synthea/export/CSVExporter.java | How do record objects turn into foreign keys? |

For an example, search the baseline patients file for the ID beginning e99962c9. Use the full Id in encounters.PATIENT, conditions.PATIENT and procedures.PATIENT. Match procedures.ENCOUNTER to encounters.Id. This patient has 38 exported condition rows and 96 procedure rows. Joining those tables on patient alone would produce 3,648 combinations. Aggregate each separately to the intended level first.

## Why a separate generator?

A JSON module is suitable for clinical states. Custom Java could integrate clinic events with lifetime disease progression and billing, but would require testing interactions across the engine. Changing only the CSV exporter would omit the actual scheduling decisions. A small Python simulation makes referral, appointment and attendance branches visible in one place and keeps the baseline repeatable. The tradeoff is that ENT care does not feed back into the original patient history, claims or FHIR. Revisit Java integration when a clinical decision must change future patient events.
