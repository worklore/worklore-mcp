"""Offline regression tests; all provider requests are mocked."""
import base64
import io
import json
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from unittest.mock import patch
from http.server import ThreadingHTTPServer

import config
import server


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.http = ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        cls.thread = threading.Thread(target=cls.http.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.thread.join()

    def setUp(self):
        server.CONNECTIONS.clear()

    def request(self, path, method='GET', token=None):
        # Use http.client so provider urlopen mocks cannot intercept local calls.
        import http.client
        conn = http.client.HTTPConnection(*self.http.server_address)
        headers = {'Authorization': 'Bearer ' + token} if token else {}
        conn.request(method, path, headers=headers)
        response = conn.getresponse()
        body = response.read()
        result = response.status, dict(response.getheaders()), json.loads(body) if body else None
        conn.close()
        return result

    def token(self):
        return {'access_token': 'provider-token', 'scope': config.SCOPES,
                'athlete': {'id': 'i98765', 'name': 'Rivera'}}

    def test_init_requires_auth_and_returns_scopes_and_bound_state(self):
        self.assertEqual(self.request('/api/intervals/auth/init', 'POST')[0], 401)
        self.assertEqual(self.request('/api/intervals/auth/init')[0], 404)
        for token, uid in [('tok-okafor', 'u_okafor'), ('tok-rivera', 'u_rivera')]:
            code, _, body = self.request('/api/intervals/auth/init', 'POST', token)
            self.assertEqual(code, 200)
            url = urllib.parse.urlsplit(body['authorize_url'])
            self.assertEqual(url.scheme + '://' + url.netloc + url.path, server.AUTHORIZE_URL)
            params = urllib.parse.parse_qs(url.query)
            self.assertEqual(params['redirect_uri'], [config.REDIRECT_URI])
            self.assertEqual(params['scope'], ['ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE'])
            self.assertEqual(server.verify_state(params['state'][0]), uid)

    def test_callback_without_app_header_and_exact_exchange_form(self):
        response = unittest.mock.MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps(self.token()).encode()
        with patch.object(server.urllib.request, 'urlopen', return_value=response) as provider:
            state = urllib.parse.quote(server.sign_state('u_rivera'))
            code, headers, _ = self.request('/api/intervals/callback?code=abc&state=' + state)
        self.assertEqual(code, 302)
        self.assertEqual(headers['Location'], '/?connected=1')
        req = provider.call_args.args[0]
        self.assertEqual(req.full_url, server.TOKEN_URL)
        self.assertEqual(urllib.parse.parse_qs(req.data.decode()), {
            'client_id': [config.CLIENT_ID], 'client_secret': [config.CLIENT_SECRET], 'code': ['abc']})
        with patch.object(server.time, 'time', return_value=9999999999):
            self.assertTrue(self.request('/api/intervals/status', token='tok-rivera')[2]['connected'])
        self.assertEqual(server.CONNECTIONS['u_rivera']['access_token'], 'provider-token')

    def test_invalid_state_never_exchanges(self):
        with patch.object(server, 'exchange_code') as exchange:
            for state in ['', 'garbage', base64.urlsafe_b64encode(b'u_rivera:bad:sig').decode()]:
                self.assertEqual(self.request('/api/intervals/callback?code=abc&state=' + state)[0], 400)
            with patch.object(server.time, 'time', return_value=1):
                expired = server.sign_state('u_rivera')
            self.assertEqual(self.request('/api/intervals/callback?code=abc&state=' + expired)[0], 400)
            exchange.assert_not_called()

    def test_provider_revocation_clears_token_but_other_failures_preserve_it(self):
        server.store_connection('u_rivera', self.token())
        for status in [403, 429, 500, 401]:
            error = urllib.error.HTTPError('https://unused', status, 'error', {}, io.BytesIO())
            with patch.object(server.urllib.request, 'urlopen', side_effect=error) as provider:
                result = self.request('/api/intervals/wellness', token='tok-rivera')
            req = provider.call_args.args[0]
            self.assertTrue(req.full_url.endswith('/api/v1/athlete/i98765/wellness'))
            self.assertEqual(req.get_header('Authorization'), 'Bearer provider-token')
            self.assertEqual(result[0], 409 if status == 401 else status)
            self.assertEqual(self.request('/api/intervals/status', token='tok-rivera')[2]['connected'], status != 401)
        self.assertIsNone(server.CONNECTIONS['u_rivera']['access_token'])
        with patch.object(server, 'intervals_get') as provider:
            self.assertEqual(self.request('/api/intervals/wellness', token='tok-rivera')[0], 409)
            provider.assert_not_called()

    def test_wellness_success_and_user_isolation(self):
        server.store_connection('u_rivera', self.token())
        with patch.object(server, 'intervals_get', return_value=(200, [{'weight': 70}])):
            self.assertEqual(self.request('/api/intervals/wellness', token='tok-rivera')[2], [{'weight': 70}])
        self.assertFalse(self.request('/api/intervals/status', token='tok-okafor')[2]['connected'])
        self.assertEqual(self.request('/api/intervals/disconnect', 'POST', 'tok-rivera')[0], 200)
        self.assertFalse(self.request('/api/intervals/status', token='tok-rivera')[2]['connected'])


if __name__ == '__main__':
    unittest.main()
