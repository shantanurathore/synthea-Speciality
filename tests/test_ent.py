import csv
from datetime import datetime
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from generate import generate


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


class HearingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.output = Path(cls.folder.name)
        cls.tables = generate(cls.output)
        cls.rows = {key: read(cls.output / (key+".csv")) for key in cls.tables}
        cls.index = {k: {r["id"]: r for r in rows} for k, rows in cls.rows.items()}

    def test_repeatable(self):
        other = self.output / "second"
        generate(other)
        for path in self.output.glob("*.csv"):
            self.assertEqual(path.read_bytes(), (other/path.name).read_bytes())
            self.assertEqual(path.read_bytes(), (ROOT/"data/clean"/path.name).read_bytes())

    def test_counts_and_keys(self):
        self.assertEqual({k: len(v) for k,v in self.rows.items()}, dict(
            organizations=1, locations=1, providers=9, patients=20, referrals=20,
            episodes=20, orders=19, appointments=23, encounters=36, procedures=16,
            service_providers=32))
        baseline = read(ROOT/"data/baseline/csv/patients.csv")
        self.assertEqual(len(baseline), 100)
        self.assertTrue(set(self.index["patients"]) <= {p["Id"] for p in baseline})
        targets = dict(patient="patients", referring="providers", ordering="providers",
                       provider="providers", clinician="providers", organization="organizations",
                       location="locations", episode="episodes", referral="referrals",
                       appointment="appointments", order="orders", encounter="encounters",
                       procedure="procedures")
        for table, rows in self.rows.items():
            self.assertEqual(len(rows), len(self.index[table]))
            for row in rows:
                self.assertTrue(row["id"])
                for key, value in row.items():
                    if key.endswith("_id") and key != "mesh_id":
                        if key == "location_id" and row.get("team") == "external":
                            continue
                        self.assertIn(value, self.index[targets[key[:-3]]])
                    if key.endswith("_at") or key == "start":
                        self.assertLess(datetime.fromisoformat(value),
                                        datetime.fromisoformat("2026-01-01T00:00:00-05:00"))

    def test_descriptions(self):
        self.assertTrue(all(v["description"] for v in self.rows["encounters"]))
        self.assertEqual({p["test_type"] for p in self.rows["procedures"]},
                         {"comprehensive", "air_bone", "air_only"})
        for p in self.rows["procedures"]:
            self.assertTrue(p["description"])
            self.assertEqual(p["mesh_id"], "D001299")
            self.assertEqual(p["test_type"], self.index["orders"][p["order_id"]]["test_type"])

    def test_journeys(self):
        def linked(table, key, value):
            return [x for x in self.rows[table] if x[key] == value]
        for ep in self.rows["episodes"]:
            ref = self.index["referrals"][ep["referral_id"]]
            self.assertEqual(self.index["providers"][ref["referring_id"]]["specialty"],"primary_care")
            appts = linked("appointments", "episode_id", ep["id"])
            orders = linked("orders", "episode_id", ep["id"])
            expected = {"returned":["attended"], "pending":[], "cancelled":["cancelled"],
                        "no_show":["no_show"], "follow_up":["attended","attended"]}[ep["outcome"]]
            self.assertEqual([a["status"] for a in appts], expected)
            self.assertEqual(len(orders), int(bool(expected)))
            self.assertEqual(ep["status"], "closed" if "attended" in expected else "open")
            for i, appt in enumerate(appts):
                self.assertLessEqual(ref["received_at"],appt["booked_at"])
                self.assertLess(appt["booked_at"],appt["scheduled_at"])
                visits = linked("encounters","appointment_id",appt["id"])
                if appt["status"] != "attended":
                    self.assertFalse(visits)
                    continue
                self.assertEqual([v["kind"] for v in visits],
                                 ["follow_up"] if i else ["audiology","consult"])
                for v in visits:
                    self.assertGreaterEqual(v["start"],appt["scheduled_at"])
                    specialty = self.index["providers"][v["clinician_id"]]["specialty"]
                    self.assertEqual(specialty,dict(audiology="audiology",consult="otolaryngology",
                                                   follow_up="physician_assistant")[v["kind"]])
                if i:
                    self.assertGreater(appt["booked_at"],consult)
                    continue
                test, consult = visits[0], visits[1]["start"]
                proc, = linked("procedures","encounter_id",test["id"])
                order, = orders
                self.assertEqual(order["id"],proc["order_id"])
                self.assertEqual(order["ordering_id"],ref["referring_id"])
                self.assertLess(order["ordered_at"],proc["performed_at"])
                self.assertLessEqual(test["start"],proc["performed_at"])
                self.assertLess(proc["performed_at"],consult)
                roles = linked("service_providers","procedure_id",proc["id"])
                self.assertEqual({r["role"]:r["provider_id"] for r in roles},
                                 dict(ordering=order["ordering_id"],rendering=test["clinician_id"]))
