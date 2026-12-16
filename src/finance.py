"""Generate a service-level teaching ledger from completed ENT encounters."""
import csv
import json
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
CENT = Decimal("0.01")


def money(value):
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_EVEN)


def settings():
    cfg = json.loads((ROOT/'config/finance.json').read_text(), parse_float=Decimal)
    props = dict(line.strip().split(' = ') for line in
                 (ROOT/'config/rcm.properties').read_text().splitlines() if line.strip())
    cfg['mode'] = props['generate.payers.adjustment_behavior']
    cfg['cap'] = Decimal(props['generate.payers.adjustment_rate'])
    if cfg['mode'] not in ('random', 'fixed', 'none'):
        raise ValueError("Unknown adjustment mode")
    for key in ('annual_initial_denial_probability', 'annual_patient_payment_probability'):
        low, high = cfg[key]
        if not 0 <= low <= high <= 1:
            raise ValueError(key)
    for key in ('decision_days', 'patient_payment_days'):
        low, high = cfg[key]
        if not 0 <= low <= high:
            raise ValueError(key)
    if not (0 <= cfg['cap'] < 1 and 0 <= cfg['patient_share'] <= 1):
        raise ValueError("Invalid adjustment or patient share")
    return cfg


def annual(cfg, year):
    def rate(key):
        low, high = cfg[key]
        draw = Random(f"{cfg['seed']}:{year}:{key}").random()
        return round(low + (high-low)*Decimal(str(draw)), 6)
    return rate('annual_initial_denial_probability'), rate('annual_patient_payment_probability')


def simulate_line(cfg, encounter, service, day, cutoff, payer_id):
    if day > cutoff:
        raise ValueError("Service after cutoff")
    deny, pay = annual(cfg, day.year)
    # Independent streams keep comparisons stable when one assumption changes.
    def rng(event):
        return Random(f"{cfg['seed']}:{day.year}:{encounter}:{event}")

    gross = money(cfg['gross_usd'][service])
    adjustment = insurer = patient = money(0)
    decision = insurer_date = patient_date = None
    status = 'self_pay'
    if payer_id:
        rate = Decimal(0)
        if cfg['mode'] == 'fixed':
            rate = cfg['cap']
        elif cfg['mode'] == 'random' and rng('apply').random() < .5:
            rate = cfg['cap'] * Decimal(str(rng('rate').random()))
        adjustment = money(gross * rate)
        decision = day + timedelta(days=rng('decision').randint(*cfg['decision_days']))
        if decision > cutoff:
            status, decision = 'pending', None
        elif rng('deny').random() < deny:
            status = 'denied_open'
        else:
            status = 'approved'
            insurer = money((gross-adjustment)*(1-cfg['patient_share']))
            insurer_date = decision if insurer else None
    if status in ('approved', 'self_pay'):
        due = gross-adjustment-insurer
        when = (decision or day) + timedelta(days=rng('lag').randint(*cfg['patient_payment_days']))
        if due and when <= cutoff and rng('collect').random() < pay:
            patient, patient_date = due, when
    return dict(encounter_id=encounter, service=service, service_date=day, as_of=cutoff,
                payer_id=payer_id, gross_charge=gross, contractual_adjustment=adjustment,
                decision_status=status, decision_date=decision, insurer_paid=insurer,
                insurer_paid_on=insurer_date, patient_paid=patient, patient_paid_on=patient_date,
                annual_denial_probability=deny, annual_patient_payment_probability=pay)


def generate_finance():
    cfg = settings()
    cutoff = date.fromisoformat(json.loads((ROOT/'config/ent_clinic.json').read_text())['cutoff'])

    def rows(table, directory='clean'):
        with (ROOT/'data'/directory/(table+'.csv')).open(newline='') as stream:
            yield from csv.DictReader(stream)

    def lookup(table, field):
        return {row['id']: row[field] for row in rows(table)}

    patients = lookup('referrals','patient_id')
    referrals = lookup('episodes','referral_id')
    episodes = lookup('appointments','episode_id')
    tests = {p['encounter_id']:p['test_type'] for p in rows('procedures')}
    payers = {p['Id']:p['NAME'] for p in rows('payers','baseline/csv')}
    history = defaultdict(list)
    for r in rows('payer_transitions','baseline/csv'):
        if r['PATIENT'] in patients.values():
            history[r['PATIENT']].append((datetime.fromisoformat(r['START_DATE']),
                datetime.fromisoformat(r['END_DATE']) if r['END_DATE'] else None, r['PAYER']))
    result = []
    for v in rows('encounters'):
        pid = patients[referrals[episodes[v['appointment_id']]]]
        start = datetime.fromisoformat(v['start'])
        matches = [key for lo,hi,key in history[pid] if lo <= start and (hi is None or start < hi)]
        if len(matches) != 1:
            raise ValueError(f"Ambiguous or missing coverage for {v['id']}")
        payer = matches[0] if payers[matches[0]] != 'NO_INSURANCE' else None
        service = tests[v['id']] if v['kind']=='audiology' else v['kind']
        result.append(simulate_line(cfg,v['id'],service,start.date(),cutoff,payer))
    out = ROOT/'data/finance'
    out.mkdir(exist_ok=True)
    with (out/'service_lines.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=list(result[0]))
        writer.writeheader()
        writer.writerows(result)
    return result


if __name__ == '__main__':
    print(len(generate_finance()), 'service lines')
