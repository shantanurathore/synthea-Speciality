CREATE TABLE IF NOT EXISTS ent.organizations (id text PRIMARY KEY, name text NOT NULL);
CREATE TABLE IF NOT EXISTS ent.locations (
  id text PRIMARY KEY, organization_id text NOT NULL REFERENCES ent.organizations, state text NOT NULL
);
CREATE TABLE IF NOT EXISTS ent.providers (
  id text PRIMARY KEY, specialty text NOT NULL, team text NOT NULL, location_id text REFERENCES ent.locations
);
CREATE TABLE IF NOT EXISTS ent.patients (
  id uuid PRIMARY KEY REFERENCES synthea_baseline.patients, birthdate date NOT NULL, first text, last text
);
CREATE TABLE IF NOT EXISTS ent.referrals (
  id text PRIMARY KEY, patient_id uuid NOT NULL REFERENCES ent.patients,
  referring_id text NOT NULL REFERENCES ent.providers, received_at timestamptz NOT NULL, reason text NOT NULL
);
CREATE TABLE IF NOT EXISTS ent.episodes (
  id text PRIMARY KEY, referral_id text NOT NULL REFERENCES ent.referrals,
  outcome text NOT NULL, status text NOT NULL CHECK (status IN ('open','closed'))
);
CREATE TABLE IF NOT EXISTS ent.appointments (
  id text PRIMARY KEY, episode_id text NOT NULL REFERENCES ent.episodes,
  location_id text NOT NULL REFERENCES ent.locations, booked_at timestamptz NOT NULL,
  scheduled_at timestamptz NOT NULL CHECK (scheduled_at >= booked_at),
  status text NOT NULL CHECK (status IN ('attended','cancelled','no_show'))
);
CREATE TABLE IF NOT EXISTS ent.orders (
  id text PRIMARY KEY, episode_id text NOT NULL REFERENCES ent.episodes,
  ordering_id text NOT NULL REFERENCES ent.providers, ordered_at timestamptz NOT NULL,
  service text NOT NULL, test_type text NOT NULL
);
CREATE TABLE IF NOT EXISTS ent.encounters (
  id text PRIMARY KEY, appointment_id text NOT NULL REFERENCES ent.appointments,
  start timestamptz NOT NULL, kind text NOT NULL, clinician_id text NOT NULL REFERENCES ent.providers,
  description text NOT NULL
);
CREATE TABLE IF NOT EXISTS ent.procedures (
  id text PRIMARY KEY, encounter_id text NOT NULL REFERENCES ent.encounters,
  order_id text NOT NULL REFERENCES ent.orders, performed_at timestamptz NOT NULL,
  service text NOT NULL, test_type text NOT NULL, description text NOT NULL, mesh_id text NOT NULL,
  cpt_code text CHECK (cpt_code ~ '^[0-9]{5}$')
);
CREATE TABLE IF NOT EXISTS ent.service_providers (
  id text PRIMARY KEY, procedure_id text NOT NULL REFERENCES ent.procedures,
  role text NOT NULL, provider_id text NOT NULL REFERENCES ent.providers,
  UNIQUE(procedure_id,role,provider_id)
);
