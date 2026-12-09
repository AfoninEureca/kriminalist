import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('protocols', Path(__file__).resolve().parents[1] / 'bot/protocols.py')
protocols = importlib.util.module_from_spec(spec)
spec.loader.exec_module(protocols)

class ProtocolTests(unittest.TestCase):
    def payload(self):
        return {'schema': 'night-v1', 'st': 999, 'checks': {
            'act': True, 'labs': {'hw': True, 'sw': True, 'dt': True},
            'hwSeen': ['serial', 'seal', 'ports'],
            'swSteps': ['capture', 'copy', 'analyze'],
            'order': ['draft', 'request', 'read', 'send'],
            'answer': 'export', 'supports': ['lab-hw', 'lab-sw', 'lab-dt'], 'mistakes': 0}}

    def test_recomputes_score_ignores_client_stars(self):
        self.assertEqual(protocols.check_night_protocol(self.payload())[:2], (1, 3))

    def test_wrong_conclusion_has_no_points(self):
        p = self.payload()
        p['checks']['answer'] = 'sale'
        self.assertEqual(protocols.check_night_protocol(p)[:2], (0, 0))

    def test_incomplete_labs_and_wrong_order_rejected(self):
        for key, value in [('labs', {'hw': True}), ('swSteps', ['analyze', 'capture', 'copy']), ('order', [])]:
            with self.subTest(key=key):
                p = self.payload()
                p['checks'][key] = value
                with self.assertRaises(ValueError):
                    protocols.check_night_protocol(p)

    def test_duplicate_evidence_rejected(self):
        p = self.payload()
        p['checks']['supports'] = ['job', 'job', 'job']
        with self.assertRaises(ValueError):
            protocols.check_night_protocol(p)

    def test_correct_answer_with_weak_evidence_gets_two(self):
        p = self.payload()
        p['checks']['supports'] = ['brief', 'job', 'revision']
        self.assertEqual(protocols.check_night_protocol(p)[:2], (1, 2))

    def test_malformed_protocols_rejected(self):
        for p in [None, [], {}, {'schema': 'night-v1', 'checks': None}]:
            with self.subTest(payload=p), self.assertRaises(ValueError):
                protocols.check_night_protocol(p)

if __name__ == '__main__':
    unittest.main()
