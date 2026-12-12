import json
import unittest
from unittest.mock import patch

import app as app_module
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

    def test_health_route(self):
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {'status': 'ok'})

    def test_security_headers_present(self):
        response = self.client.get('/')
        self.assertEqual(response.headers.get('X-Content-Type-Options'), 'nosniff')
        self.assertEqual(response.headers.get('X-Frame-Options'), 'DENY')
        self.assertIn('Content-Security-Policy', response.headers)
        self.assertEqual(
            response.headers.get('Referrer-Policy'),
            'strict-origin-when-cross-origin',
        )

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
            'feedback': 'Feeling confident and prepared for class.',
        }
        response = self.client.post(
            '/predict',
            data=json.dumps(payload),
            content_type='application/json',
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
            'feedback': 'Test',
        }
        response = self.client.post(
            '/predict',
            data=json.dumps(payload),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.get_json())

    def test_predict_rejects_null_and_non_finite_and_out_of_bounds(self):
        invalid_payloads = [
            [],
            {'marks': None, 'attendance': 90, 'sleep_hours': 7, 'screen_time': 3, 'assignment_delay': 0, 'feedback': 'ok'},
            {'marks': float('nan'), 'attendance': 90, 'sleep_hours': 7, 'screen_time': 3, 'assignment_delay': 0, 'feedback': 'ok'},
            {'marks': 150, 'attendance': 90, 'sleep_hours': 7, 'screen_time': 3, 'assignment_delay': 0, 'feedback': 'ok'},
            {'marks': 85, 'attendance': 90, 'sleep_hours': -1, 'screen_time': 3, 'assignment_delay': 0, 'feedback': 'ok'},
            {'marks': 85, 'attendance': 90, 'sleep_hours': 7, 'screen_time': 3, 'assignment_delay': 0, 'feedback': 123},
            {'marks': 85, 'attendance': 90, 'sleep_hours': 7, 'screen_time': 3, 'assignment_delay': 0, 'feedback': 'a' * 5001},
        ]
        for payload in invalid_payloads:
            response = self.client.post(
                '/predict',
                data=json.dumps(payload),
                content_type='application/json',
            )
            self.assertEqual(response.status_code, 400, f'Expected 400 for {payload}')
            self.assertIn('error', response.get_json())

    def test_predict_rate_limiting(self):
        payload = {
            'marks': 85,
            'attendance': 90,
            'sleep_hours': 7,
            'screen_time': 3,
            'assignment_delay': 0,
            'feedback': 'Rate limit check',
        }
        app.config['ENABLE_RATE_LIMIT_IN_TESTS'] = True
        try:
            with patch.object(app_module, 'RATE_LIMIT_PER_MINUTE', 2):
                app_module._request_timestamps.clear()
                r1 = self.client.post('/predict', data=json.dumps(payload), content_type='application/json')
                r2 = self.client.post('/predict', data=json.dumps(payload), content_type='application/json')
                r3 = self.client.post('/predict', data=json.dumps(payload), content_type='application/json')
                self.assertEqual(r1.status_code, 200)
                self.assertEqual(r2.status_code, 200)
                self.assertEqual(r3.status_code, 429)
        finally:
            app.config['ENABLE_RATE_LIMIT_IN_TESTS'] = False
            app_module._request_timestamps.clear()


if __name__ == '__main__':
    unittest.main()
