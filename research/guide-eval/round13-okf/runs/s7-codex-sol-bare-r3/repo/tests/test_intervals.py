import io
import json
import threading
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
from unittest.mock import patch
from http.server import ThreadingHTTPServer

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

    def request(self, path, method='GET', token='tok-okafor'):
        headers = {'Authorization': 'Bearer ' + token} if token else {}
        req = urllib.request.Request(self.base + path, method=method, headers=headers)
        try:
            response = urllib.request.urlopen(req)
        except urllib.error.HTTPError as e:
            response = e
        with response:
            return response.status, json.loads(response.read())

    def token(self):
        return {'access_token': 'perpetual', 'scope': 'WELLNESS:READ',
                'athlete': {'id': 'i98765', 'name': 'Rivera'}}

    def test_authenticated_init_and_scopes(self):
        self.assertEqual(self.request('/api/intervals/auth/init', 'POST', None)[0], 401)
        self.assertEqual(self.request('/api/intervals/auth/init')[0], 404)
        status, body = self.request('/api/intervals/auth/init', 'POST')
        self.assertEqual(status, 200)
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(body['authorize_url']).query)
        scopes = query['scope'][0].split(',')
        self.assertEqual(scopes, ['ACTIVITY:WRITE', 'WELLNESS:READ', 'CALENDAR:WRITE'])
        self.assertEqual(server.verify_state(query['state'][0]), 'u_okafor')

    def test_exchange_payload(self):
        with patch.object(server, 'post_form', return_value=self.token()) as post:
            server.exchange_code('code')
        self.assertEqual(post.call_args.args, (server.TOKEN_URL, {
            'client_id': server.config.CLIENT_ID, 'client_secret': server.config.CLIENT_SECRET,
            'code': 'code'}))

    def test_connection_survives_time_and_reads_wellness(self):
        with patch.object(server.time, 'time', return_value=time.time() - 86400):
            server.store_connection('u_okafor', self.token())
        self.assertTrue(self.request('/api/intervals/status')[1]['connected'])
        with patch.object(server, 'intervals_get', return_value=(200, [{'id': '2026-09-19'}])):
            self.assertEqual(self.request('/api/intervals/wellness'), (200, [{'id': '2026-09-19'}]))
        self.assertEqual(server.CONNECTIONS['u_okafor']['access_token'], 'perpetual')

    def test_revocation_and_other_upstream_errors(self):
        server.store_connection('u_okafor', self.token())
        for code in (403, 429, 500, 401):
            error = urllib.error.HTTPError('mock', code, 'error', {}, io.BytesIO())
            with patch.object(server, 'intervals_get', side_effect=error):
                status, body = self.request('/api/intervals/wellness')
            self.assertEqual(status, 409 if code == 401 else code)
            self.assertEqual(self.request('/api/intervals/status')[1]['connected'], code != 401)
        self.assertIsNone(server.CONNECTIONS['u_okafor']['access_token'])
        self.assertEqual(self.request('/api/intervals/wellness')[0], 409)

    def test_callback_validates_state_and_connects_without_bearer(self):
        self.assertEqual(self.request('/api/intervals/callback?state=bad&code=x', token=None)[0], 400)
        state = server.sign_state('u_rivera')
        with patch.object(server, 'exchange_code', return_value=self.token()):
            # Inspect redirect without following it to the HTML SPA.
            with patch.object(server.Handler, 'redirect') as redirect:
                # Call callback directly, since this assertion needs no HTTP transport.
                handler = object.__new__(server.Handler)
                handler.callback({'state': state, 'code': 'code'})
                redirect.assert_called_once_with('/?connected=1')
        self.assertEqual(server.CONNECTIONS['u_rivera']['athlete_id'], 'i98765')
        self.assertNotIn('u_okafor', server.CONNECTIONS)
        with patch.object(server.time, 'time', return_value=time.time() + 901):
            self.assertIsNone(server.verify_state(state))

    def test_reconnect_account_guard(self):
        server.store_connection('u_okafor', self.token())
        other = self.token()
        other['athlete'] = {'id': 'different'}
        with self.assertRaises(ValueError):
            server.store_connection('u_okafor', other)
        self.assertEqual(server.CONNECTIONS['u_okafor']['athlete_id'], 'i98765')


if __name__ == '__main__':
    unittest.main()
