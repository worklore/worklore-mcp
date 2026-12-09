import io
import json
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from unittest.mock import patch
from http.server import ThreadingHTTPServer

import server


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        server.CONNECTIONS.clear()
        self.http = ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        self.thread = threading.Thread(target=self.http.serve_forever, daemon=True)
        self.thread.start()
        self.base = 'http://127.0.0.1:' + str(self.http.server_port)

    def tearDown(self):
        self.http.shutdown()
        self.http.server_close()
        self.thread.join()

    def request(self, path, method='GET', auth=True):
        req = urllib.request.Request(self.base + path, method=method,
            headers={'Authorization': 'Bearer tok-okafor'} if auth else {})
        try:
            response = urllib.request.urlopen(req)
        except urllib.error.HTTPError as e:
            response = e
        with response:
            return response.status, json.load(response)

    def test_init_requires_authenticated_post_and_scopes_are_unique(self):
        self.assertEqual(self.request('/api/intervals/auth/init')[0], 405)
        self.assertEqual(self.request('/api/intervals/auth/init', 'POST', False)[0], 401)
        code, body = self.request('/api/intervals/auth/init', 'POST')
        self.assertEqual(code, 200)
        params = urllib.parse.parse_qs(urllib.parse.urlsplit(body['authorize_url']).query)
        self.assertEqual(params['scope'], ['ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE'])
        self.assertEqual(server.verify_state(params['state'][0]), 'u_okafor')

    def test_callback_and_persistent_token(self):
        tok = {'access_token': 'test-token', 'athlete': {'id': 'i123', 'name': 'Test'}, 'scope': 'WELLNESS:READ'}
        # Callback redirects to the SPA; urllib follows it, so inspect the HTML response.
        state = server.sign_state('u_okafor')
        with patch('server.post_form', return_value=tok) as post:
            with urllib.request.urlopen(self.base + '/api/intervals/callback?' + urllib.parse.urlencode({'code': 'abc', 'state': state})) as r:
                self.assertEqual(r.status, 200)
            post.assert_called_once_with(server.TOKEN_URL, {'client_id': server.config.CLIENT_ID, 'client_secret': server.config.CLIENT_SECRET, 'code': 'abc'})
        with patch('server.time.time', return_value=9999999999):
            self.assertTrue(self.request('/api/intervals/status')[1]['connected'])
        with patch('server.intervals_get', return_value=(200, [])):
            self.assertEqual(self.request('/api/intervals/wellness'), (200, []))
        with self.assertRaises(ValueError):
            server.store_connection('u_okafor', dict(tok, athlete={'id': 'other'}))
        self.assertEqual(server.CONNECTIONS['u_okafor']['athlete_id'], 'i123')
        for status in (403, 429, 500, 401):
            error = urllib.error.HTTPError('mock', status, 'test', {}, io.BytesIO())
            with patch('server.intervals_get', side_effect=error):
                self.assertEqual(self.request('/api/intervals/wellness')[0], 409 if status == 401 else status)
            self.assertEqual(self.request('/api/intervals/status')[1]['connected'], status != 401)
        self.assertIsNone(server.CONNECTIONS['u_okafor']['access_token'])

    def test_bad_state_never_exchanges_code(self):
        with patch('server.time.time', return_value=1000):
            state = server.sign_state('u_okafor')
        with patch('server.exchange_code') as exchange:
            for now in (999, 1901):
                with patch('server.time.time', return_value=now):
                    self.assertIsNone(server.verify_state(state))
            self.assertEqual(self.request('/api/intervals/callback?code=abc&state=bad', auth=False)[0], 400)
            exchange.assert_not_called()
        self.assertIsNone(server.verify_state('garbage'))


if __name__ == '__main__':
    unittest.main()
