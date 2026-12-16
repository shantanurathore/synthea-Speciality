from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from finance import annual, settings, simulate_line


class FinanceTest(unittest.TestCase):
    def setUp(self):
        self.cfg = settings()
        self.day = date(2025, 1, 1)
        self.cutoff = self.day + timedelta(days=150)

    def line(self, payer='payer', key='V1'):
        return simulate_line(self.cfg, key, 'consult', self.day, self.cutoff, payer)

    def test_seed_and_year(self):
        result = self.line()
        self.assertEqual(result, self.line())
        self.assertNotEqual(annual(self.cfg, 2025), annual(self.cfg, 2026))
        self.cfg['seed'] += 1
        self.assertNotEqual(result, self.line())

    def test_coverage_and_timing(self):
        self.cfg.update(mode='fixed', cap=Decimal('.10'), decision_days=[5,5],
                        annual_initial_denial_probability=[0,0],
                        annual_patient_payment_probability=[1,1], patient_payment_days=[4,4])
        self.cutoff = self.day
        line = self.line()
        self.assertEqual(line['decision_status'],'pending')
        self.assertIsNone(line['decision_date'])
        self.assertEqual(line['contractual_adjustment'], line['gross_charge']/10)
        self.assertEqual(self.line(None)['contractual_adjustment'], 0)
        self.cutoff += timedelta(days=5)
        self.assertEqual(self.line()['patient_paid'], 0)
        self.cutoff += timedelta(days=4)
        line = self.line()
        self.assertEqual(line['patient_paid']+line['insurer_paid']+line['contractual_adjustment'],
                         line['gross_charge'])

    def test_denial_is_open(self):
        self.cfg.update(mode='none',annual_initial_denial_probability=[1,1])
        line = self.line()
        self.assertEqual(line['decision_status'],'denied_open')
        self.assertEqual(line['insurer_paid']+line['patient_paid']+line['contractual_adjustment'],0)
        self.assertEqual(self.line(None)['decision_status'],'self_pay')

    def test_random_bounds(self):
        self.cfg.update(mode='random', cap=Decimal('.10'))
        for i in range(100):
            line = self.line(key=str(i))
            self.assertTrue(0 <= line['contractual_adjustment'] <= line['gross_charge']/10)
            self.assertLessEqual(line['contractual_adjustment']+line['patient_paid']+
                                 line['insurer_paid'],line['gross_charge'])
