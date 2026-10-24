import unittest
from models.hybrid_model import HybridMentalHealthModel, get_dummy_data


class TestHybridMentalHealthModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = HybridMentalHealthModel()
        cls.model.train(get_dummy_data())

    def test_clean_text(self):
        raw = "Hello, World! I am STRESSED..."
        cleaned = self.model.clean_text(raw)
        self.assertEqual(cleaned, "hello world i am stressed")

    def test_prediction_structure(self):
        student_data = {
            'marks': 45.0,
            'attendance': 55.0,
            'sleep_hours': 4.0,
            'screen_time': 9.0,
            'assignment_delay': 5.0,
            'feedback': "I am feeling overwhelmed and stressed about exams."
        }
        res = self.model.predict(student_data)
        self.assertIn('rf_probs', res)
        self.assertIn('nlp_probs', res)
        self.assertIn('final_probs', res)
        self.assertIn('risk_index', res)
        self.assertIn('risk_label', res)
        self.assertIn(res['risk_index'], [0, 1, 2])
        self.assertEqual(len(res['final_probs']), 3)

    def test_feature_importance(self):
        fi = self.model.get_feature_importance()
        expected_cols = {'marks', 'attendance', 'sleep_hours', 'screen_time', 'assignment_delay'}
        self.assertEqual(set(fi.keys()), expected_cols)
        for val in fi.values():
            self.assertGreaterEqual(val, 0.0)

    def test_recommendations(self):
        student_high = {
            'marks': 35.0,
            'attendance': 40.0,
            'sleep_hours': 4.0,
            'screen_time': 8.0,
            'assignment_delay': 5.0,
            'feedback': "severe stress"
        }
        rec_high = self.model.get_recommendations(2, student_high)
        self.assertTrue(any("HIGH" in r for r in rec_high))
        self.assertTrue(any("sleep" in r.lower() for r in rec_high))

        rec_med = self.model.get_recommendations(1, student_high)
        self.assertTrue(any("MEDIUM" in r for r in rec_med))

        rec_low = self.model.get_recommendations(0, student_high)
        self.assertTrue(any("LOW" in r for r in rec_low))


if __name__ == '__main__':
    unittest.main()
