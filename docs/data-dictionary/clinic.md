# Clinic CSV guide

Each file has a unique string key called id. Keys are scoped to one run. All event timestamps use ISO 8601 with the Massachusetts UTC offset. Dates of birth use YYYY-MM-DD. Values for services and roles are local teaching labels.

| Table | One row | Fields and links |
|---|---|---|
| patients | Referred adult | id matches baseline patients.Id. first, last and birthdate come from that row. |
| organizations | Clinic | name identifies the simulated practice. |
| locations | Site | organization_id links to organizations. state is MA. |
| providers | Individual | specialty, team and location_id. External referrers have no clinic location. |
| referrals | Intake | patient_id, referring_id → providers, received_at and reason. |
| episodes | Course of care | referral_id, status (open or closed) and outcome at cutoff. |
| appointments | Booking | episode_id, location_id, booked_at, scheduled_at and status (attended, cancelled or no_show). |
| orders | Test request | episode_id, ordering_id → providers, ordered_at and service. A request can remain unfulfilled. |
| encounters | Clinician interaction | appointment_id, start, kind and clinician_id → providers. |
| procedures | Performed test | encounter_id, order_id, performed_at and service. |
| service_providers | One role per procedure and provider | procedure_id, provider_id and role (ordering or rendering). |

An episode can be pending with no appointment. A cancellation or missed appointment leaves the episode open. A coordinated attended booking has two encounters. A returned episode ends after consultation. A follow_up episode closes after the physician assistant visit. No supervision or billing relationships are inferred.

To count tests after joining service_providers, count distinct procedure IDs. To count intake including pending cases, start from referrals and left join episodes and appointments. Count distinct referral IDs to avoid counting a follow-up twice.
