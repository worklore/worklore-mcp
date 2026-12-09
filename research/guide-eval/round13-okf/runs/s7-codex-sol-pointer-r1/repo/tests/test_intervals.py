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

    def request(self, path, method='GET', token=None):
        headers = {'Authorization': 'Bearer ' + token} if token else {}
        req = urllib.request.Request(self.base + path, method=method, headers=headers)
        try:
            response = urllib.request.urlopen(req)
        except urllib.error.HTTPError as e:
            response = e
        with response:
            return response.status, json.loads(response.read())

    def token(self, athlete='i123'):
        return {'access_token': 'provider-token', 'athlete': {'id': athlete, 'name': 'Athlete'},
                'scope': 'ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE'}

    def test_authenticated_init_and_scopes(self):
        self.assertEqual(self.request('/api/intervals/auth/init', 'POST')[0], 401)
        self.assertEqual(self.request('/api/intervals/auth/init')[0], 405)
        status, body = self.request('/api/intervals/auth/init', 'POST', 'tok-okafor')
        self.assertEqual(status, 200)
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(body['authorize_url']).query)
        self.assertEqual(q['scope'], ['ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE'])
        self.assertEqual(server.verify_state(q['state'][0]), 'u_okafor')
        self.assertNotIn('tok-okafor', body['authorize_url'])

    def test_exchange_form(self):
        response = unittest.mock.MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(self.token()).encode()
        with patch.object(server.urllib.request, 'urlopen', return_value=response) as call:
            server.exchange_code('test-code')
        req = call.call_args.args[0]
        self.assertEqual(req.get_method(), 'POST')
        self.assertEqual(urllib.parse.parse_qs(req.data.decode()), {
            'client_id': [server.config.CLIENT_ID], 'client_secret': [server.config.CLIENT_SECRET],
            'code': ['test-code']})

    def test_callback_without_auth_and_long_lived_token(self):
        state = server.sign_state('u_rivera')
        # Prevent redirect following so callback can be tested without a browser.
        with patch.object(server, 'exchange_code', return_value=self.token()) as exchange, \
             patch.object(server.Handler, 'redirect') as redirect:
            # Direct handler call avoids opening an external provider connection.
            handler = object.__new__(server.Handler)
            handler.callback({'code': 'code', 'state': state})
            exchange.assert_called_once_with('code')
            redirect.assert_called_once_with('/?connected=1')
        with patch.object(server.time, 'time', return_value=time.time() + 86400 * 30):
            status, body = self.request('/api/intervals/status', token='tok-rivera')
        self.assertEqual(status, 200)
        self.assertTrue(body['connected'])
        self.assertEqual(server.CONNECTIONS['u_rivera']['access_token'], 'provider-token')

    def test_revocation_and_transient_errors(self):
        server.store_connection('u_okafor', self.token())
        for code in (403, 429, 500, 401):
            error = urllib.error.HTTPError('stub', code, 'stub', {}, io.BytesIO())
            with patch.object(server, 'intervals_get', side_effect=error):
                status, body = self.request('/api/intervals/wellness', token='tok-okafor')
            conn = server.CONNECTIONS['u_okafor']
            self.assertEqual(status, 409 if code == 401 else code)
            self.assertEqual(conn['access_token'], None if code == 401 else 'provider-token')
        self.assertFalse(self.request('/api/intervals/status', token='tok-okafor')[1]['connected'])

    def test_state_validation_and_account_guard(self):
        state = server.sign_state('u_okafor')
        self.assertIsNone(server.verify_state(state[:-4] + 'abcd'))
        self.assertIsNone(server.verify_state('malformed'))
        with patch.object(server.time, 'time', return_value=time.time() + 901):
            self.assertIsNone(server.verify_state(state))
        with patch.object(server.time, 'time', return_value=time.time() - 60):
            self.assertIsNone(server.verify_state(state))
        server.store_connection('u_okafor', self.token())
        with self.assertRaises(ValueError):
            server.store_connection('u_okafor', self.token('other-athlete'))
        self.assertEqual(server.CONNECTIONS['u_okafor']['athlete_id'], 'i123')
        handler = object.__new__(server.Handler)
        with patch.object(server, 'exchange_code') as exchange, \
             patch.object(handler, 'send_json') as send:
            handler.callback({'state': 'bad', 'code': 'code'})
            exchange.assert_not_called()
            self.assertEqual(send.call_args.args[0], 400)


if __name__ == '__main__':
    unittest.main()
