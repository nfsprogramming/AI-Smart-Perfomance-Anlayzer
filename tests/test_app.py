import unittest
import json
from app import app


class TestAppEndpoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config['TESTING'] = True
        cls.client = app.test_client()

    def test_home_route(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'AI Smart Performance', response.data)

    def test_favicon_route(self):
        response = self.client.get('/favicon.ico')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'image/png')
        response.close()

    def test_predict_success(self):
        payload = {
            'marks': 85,
            'attendance': 90,
            'sleep_hours': 7,
            'screen_time': 3,
            'assignment_delay': 0,
            'feedback': 'Feeling confident and prepared for class.'
        }
        response = self.client.post(
            '/predict',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn('prediction', data)
        self.assertIn('recommendations', data)
        self.assertIn('feature_importance', data)
        self.assertIn('risk_label', data['prediction'])

    def test_predict_invalid_data_types(self):
        payload = {
            'marks': 'invalid_marks',
            'attendance': 90,
            'sleep_hours': 7,
            'screen_time': 3,
            'assignment_delay': 0,
            'feedback': 'Test'
        }
        response = self.client.post(
            '/predict',
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertIn('error', data)


if __name__ == '__main__':
    unittest.main()
