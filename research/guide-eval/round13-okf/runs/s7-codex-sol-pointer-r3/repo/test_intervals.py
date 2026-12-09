import io
import json
import threading
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
from unittest.mock import patch

import server


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.http = server.ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        cls.thread = threading.Thread(target=cls.http.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = 'http://127.0.0.1:' + str(cls.http.server_port)

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.thread.join()

    def setUp(self):
        server.CONNECTIONS.clear()

    def request(self, path, method='GET', auth=True):
        req = urllib.request.Request(self.base + path, method=method,
            headers={'Authorization': 'Bearer tok-okafor'} if auth else {})
        try:
            response = urllib.request.urlopen(req)
        except urllib.error.HTTPError as e:
            response = e
        with response:
            return response.status, json.load(response)

    def token(self, athlete='i123'):
        return {'access_token': 'secret', 'athlete': {'id': athlete, 'name': 'Athlete'},
                'scope': 'WELLNESS:READ'}

    def test_init_requires_authenticated_post_and_returns_url(self):
        self.assertEqual(self.request('/api/intervals/auth/init', 'POST', False)[0], 401)
        self.assertEqual(self.request('/api/intervals/auth/init')[0], 405)
        code, body = self.request('/api/intervals/auth/init', 'POST')
        self.assertEqual(code, 200)
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(body['authorize_url']).query)
        self.assertEqual(server.verify_state(q['state'][0]), 'u_okafor')
        scopes = q['scope'][0].split(',')
        self.assertEqual(scopes, ['ACTIVITY:WRITE', 'WELLNESS:READ', 'CALENDAR:WRITE'])

    def test_state_validation(self):
        with patch('server.time.time', return_value=1000):
            state = server.sign_state('u_okafor')
        for now in (999, 1901):
            with patch('server.time.time', return_value=now):
                self.assertIsNone(server.verify_state(state))
        self.assertIsNone(server.verify_state('bad'))
        self.assertIsNone(server.verify_state(state[:-5] + 'xxxxx'))

    def test_exchange_fields(self):
        with patch('server.post_form', return_value=self.token()) as post:
            server.exchange_code('code')
        self.assertEqual(post.call_args.args[1], {'client_id': server.config.CLIENT_ID,
            'client_secret': server.config.CLIENT_SECRET, 'code': 'code'})

    def test_callback_without_app_auth_and_no_invented_expiry(self):
        # Capture redirect so this local test cannot follow any external URL.
        with patch.object(server.Handler, 'redirect', lambda handler, url: handler.send_json(200, {'location': url})), patch('server.exchange_code', return_value=self.token()):
            state = server.sign_state('u_okafor')
            code, body = self.request('/api/intervals/callback?' + urllib.parse.urlencode({'state': state, 'code': 'code'}), auth=False)
        self.assertEqual(code, 200)
        self.assertEqual(body['location'], '/?connected=1')
        with patch('server.time.time', return_value=time.time() + 7200):
            self.assertTrue(self.request('/api/intervals/status')[1]['connected'])
        self.assertNotIn('expires_at', server.CONNECTIONS['u_okafor'])

    def test_mismatch_preserves_connection(self):
        server.store_connection('u_okafor', self.token())
        with self.assertRaises(ValueError):
            server.store_connection('u_okafor', self.token('other'))
        self.assertEqual(server.CONNECTIONS['u_okafor']['athlete_id'], 'i123')

    def test_revocation_only_on_401(self):
        for status in (403, 429, 500, 401):
            server.store_connection('u_okafor', self.token())
            error = urllib.error.HTTPError('local', status, 'error', {}, io.BytesIO())
            with patch('server.intervals_get', side_effect=error):
                self.assertEqual(self.request('/api/intervals/wellness')[0], status)
            connected = self.request('/api/intervals/status')[1]['connected']
            self.assertEqual(connected, status != 401)
        self.assertIsNone(server.CONNECTIONS['u_okafor']['access_token'])
        self.assertEqual(self.request('/api/intervals/wellness')[0], 409)


if __name__ == '__main__':
    unittest.main()
