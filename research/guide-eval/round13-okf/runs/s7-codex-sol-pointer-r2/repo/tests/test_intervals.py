import io
import json
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer
from unittest.mock import patch

import server


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.http = ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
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
        headers = {'Authorization': 'Bearer tok-okafor'} if auth else {}
        req = urllib.request.Request(self.base + path, headers=headers, method=method)
        try:
            response = urllib.request.urlopen(req)
        except urllib.error.HTTPError as e:
            response = e
        with response:
            return response.status, json.load(response)

    def token(self, athlete='i123'):
        return {'access_token': 'provider-token', 'athlete': {'id': athlete, 'name': 'Test'},
                'scope': 'ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE'}

    def test_init_requires_authenticated_post_and_unique_scopes(self):
        self.assertEqual(self.request('/api/intervals/auth/init', 'POST', False)[0], 401)
        self.assertEqual(self.request('/api/intervals/auth/init')[0], 405)
        code, body = self.request('/api/intervals/auth/init', 'POST')
        self.assertEqual(code, 200)
        params = urllib.parse.parse_qs(urllib.parse.urlsplit(body['authorize_url']).query)
        self.assertEqual(server.verify_state(params['state'][0]), 'u_okafor')
        self.assertEqual(params['scope'], ['ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE'])

    def test_exchange_contract(self):
        with patch('server.post_form', return_value=self.token()) as post:
            server.exchange_code('code')
        self.assertEqual(post.call_args.args, (server.TOKEN_URL, {
            'client_id': server.config.CLIENT_ID, 'client_secret': server.config.CLIENT_SECRET,
            'code': 'code'}))

    def test_callback_without_app_auth_and_token_survives_time(self):
        state = server.sign_state('u_okafor')
        # Prevent the test client following the successful callback redirect.
        with patch('server.exchange_code', return_value=self.token()), patch.object(server.Handler, 'redirect', lambda h, url: h.send_json(200, {'redirect': url})):
            self.assertEqual(self.request('/api/intervals/callback?' + urllib.parse.urlencode({'state': state, 'code': 'code'}), auth=False), (200, {'redirect': '/?connected=1'}))
        with patch('server.time.time', return_value=9999999999):
            self.assertTrue(self.request('/api/intervals/status')[1]['connected'])
        self.assertEqual(server.CONNECTIONS['u_okafor']['access_token'], 'provider-token')

    def test_state_validation_before_exchange(self):
        with patch('server.time.time', return_value=1000):
            state = server.sign_state('u_okafor')
        for now in (999, 1901):
            with patch('server.time.time', return_value=now):
                self.assertIsNone(server.verify_state(state))
        for state in ('', 'bad', server.sign_state('unknown')):
            with patch('server.exchange_code') as exchange:
                self.assertEqual(self.request('/api/intervals/callback?' + urllib.parse.urlencode({'state': state, 'code': 'code'}), auth=False)[0], 400)
                exchange.assert_not_called()

    def test_reconnect_mismatch_preserves_connection(self):
        server.store_connection('u_okafor', self.token())
        old = server.CONNECTIONS['u_okafor'].copy()
        with self.assertRaises(server.AthleteMismatch):
            server.store_connection('u_okafor', self.token('different'))
        self.assertEqual(server.CONNECTIONS['u_okafor'], old)

    def test_only_provider_401_disconnects(self):
        for status in (403, 429, 500, 401):
            server.store_connection('u_okafor', self.token())
            error = urllib.error.HTTPError('local-mock', status, 'error', {}, io.BytesIO())
            with patch('server.intervals_get', side_effect=error):
                self.assertEqual(self.request('/api/intervals/wellness')[0], status)
            conn = server.CONNECTIONS['u_okafor']
            self.assertEqual(conn['status'] == 'connected', status != 401)
            if status == 401:
                self.assertIsNone(conn['access_token'])
                self.assertFalse(self.request('/api/intervals/status')[1]['connected'])


if __name__ == '__main__':
    unittest.main()
