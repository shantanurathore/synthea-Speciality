"""One coordinated hearing appointment can contain two distinct encounters."""
from datetime import datetime, timedelta
from random import Random
from zoneinfo import ZoneInfo

ZONE = ZoneInfo("America/New_York")


def simulate(patients, config):
    cutoff = datetime.fromisoformat(config["cutoff"]).replace(tzinfo=ZONE)
    rng = Random(config["seed"])
    outcomes = [name for name, count in config["outcomes"].items() for _ in range(count)]
    rng.shuffle(outcomes)
    eligible = sorted((p for p in patients if not p["DEATHDATE"]
                       and p["BIRTHDATE"] <= f"{cutoff.year-18}-01-01"), key=lambda p: p["Id"])
    cohort = rng.sample(eligible, len(outcomes))
    tables = {}
    # Explicit teaching scenarios, independent of patient demographics.
    tests = [
        ("comprehensive", "Air and bone hearing thresholds, speech reception and word recognition"),
        ("air_bone", "Pure-tone hearing thresholds by air and bone conduction"),
        ("air_only", "Pure-tone hearing thresholds by air conduction only"),
    ]
    descriptions = {
        "audiology": "Outpatient hearing assessment by an audiologist",
        "consult": "ENT evaluation of hearing concerns and review of the audiogram",
        "follow_up": "Return visit with physician assistant to review hearing symptoms and care plan",
    }

    def add(table, key, **fields):
        row = {"id": key}
        if table == "encounters":
            fields["description"] = descriptions[fields["kind"]]
        for field, value in fields.items():
            row[field] = value.isoformat() if isinstance(value, datetime) else value
        tables.setdefault(table, []).append(row)
        return key

    add("organizations", "ORG1", name="Example Hearing and ENT")
    add("locations", "MA1", organization_id="ORG1", state="MA")
    for code, specialty in [("ENT1", "otolaryngology"), ("ENT2", "otolaryngology"),
                            ("AUD1", "audiology"), ("PA1", "physician_assistant")]:
        add("providers", code, specialty=specialty, team="hearing", location_id="MA1")
    for n in range(1, 6):
        add("providers", f"PCP{n}", specialty="primary_care", team="external", location_id="")

    slot = cutoff - timedelta(days=77) + timedelta(hours=9)
    for n, (patient, outcome) in enumerate(zip(cohort, outcomes), 1):
        pid = add("patients", patient["Id"], birthdate=patient["BIRTHDATE"],
                  first=patient["FIRST"], last=patient["LAST"])
        pcp = f"PCP{1+(n-1)%5}"
        ent = f"ENT{1+(n-1)%2}"
        # One slot per weekday. Reserve the last day for an unbooked intake.
        while slot.weekday() >= 5:
            slot += timedelta(days=1)
        day = slot
        slot += timedelta(days=1)
        received = cutoff.replace(hour=10) if outcome == "pending" else day - timedelta(days=7)
        ref = add("referrals", f"R{n:02}", patient_id=pid, referring_id=pcp,
                  received_at=received, reason="hearing_concern")
        ep = add("episodes", f"E{n:02}", referral_id=ref, outcome=outcome,
                 status="closed" if outcome in ("returned", "follow_up") else "open")
        if outcome == "pending":
            continue
        variant, description = tests[n % len(tests)]
        order = add("orders", f"O{n:02}", episode_id=ep, ordering_id=pcp,
                    ordered_at=received, service="audiogram", test_type=variant)
        status = outcome if outcome in ("cancelled", "no_show") else "attended"
        appt = add("appointments", f"A{n:02}", episode_id=ep, location_id="MA1",
                   booked_at=received+timedelta(hours=1), scheduled_at=day, status=status)
        if status != "attended":
            continue
        test = add("encounters", f"V{n:02}A", appointment_id=appt, start=day,
                   kind="audiology", clinician_id="AUD1")
        proc = add("procedures", f"P{n:02}", encounter_id=test, order_id=order,
                   performed_at=day+timedelta(minutes=5), service="audiogram",
                   test_type=variant, description=description, mesh_id="D001299")
        for role, clinician in [("ordering", pcp), ("rendering", "AUD1")]:
            add("service_providers", proc+"-"+role, procedure_id=proc, role=role,
                provider_id=clinician)
        add("encounters", f"V{n:02}B", appointment_id=appt, start=day+timedelta(minutes=45),
            kind="consult", clinician_id=ent)
        if outcome == "follow_up":
            later = day+timedelta(days=14, hours=5)
            follow = add("appointments", f"A{n:02}F", episode_id=ep, location_id="MA1",
                         booked_at=day+timedelta(hours=2), scheduled_at=later, status="attended")
            add("encounters", f"V{n:02}F", appointment_id=follow, start=later,
                kind="follow_up", clinician_id="PA1")
    return tables
