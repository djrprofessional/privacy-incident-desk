import json
import unittest
from pathlib import Path
from desk import assess, redact


class DeskTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads((Path(__file__).resolve().parents[1] / 'examples/vendor_exposure.json').read_text())

    def test_clock(self):
        result = assess(self.case, '2026-01-13T09:00:00Z')
        self.assertEqual(result['indicative_72h_marker']['hours_remaining'], 48)
        self.assertTrue(any('Article 34' in a for a in result['actions']))

    def test_overdue(self):
        self.assertTrue(assess(self.case, '2026-01-16T09:00:00Z')['indicative_72h_marker']['passed'])

    def test_processor(self):
        self.case['role'] = 'processor'
        result = assess(self.case, '2026-01-13T09:00:00Z')
        self.assertIsNone(result['indicative_72h_marker'])
        self.assertIn('33(2)', result['gdpr_review'])

    def test_unlikely(self):
        self.case['individual_risk'] = 'unlikely'
        self.assertIsNone(assess(self.case, '2026-01-13T09:00:00Z')['indicative_72h_marker'])

    def test_redaction(self):
        text, counts = redact('test@example.invalid 000-00-0000')
        self.assertEqual(text, '[EMAIL] [US_SSN_LIKE]')
        self.assertEqual(counts['email'], 1)

    def test_unknown_awareness(self):
        self.case['awareness_at'] = None
        self.assertIsNone(assess(self.case)['indicative_72h_marker'])

    def test_naive_time(self):
        self.case['awareness_at'] = '2026-01-12T09:00:00'
        with self.assertRaises(ValueError):
            assess(self.case)
