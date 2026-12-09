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
        except urllib.error.HTTPError as error:
            response = error
        with response:
            return response.status, json.loads(response.read())

    def test_init_requires_authenticated_post_and_builds_valid_scopes(self):
        self.assertEqual(self.request('/api/intervals/auth/init', 'POST', None)[0], 401)
        self.assertEqual(self.request('/api/intervals/auth/init')[0], 404)
        code, body = self.request('/api/intervals/auth/init', 'POST')
        self.assertEqual(code, 200)
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(body['authorize_url']).query)
        self.assertEqual(server.verify_state(query['state'][0]), 'u_okafor')
        self.assertEqual(query['redirect_uri'], [server.config.REDIRECT_URI])
        self.assertEqual(query['scope'][0].split(','),
                         ['ACTIVITY:WRITE', 'WELLNESS:READ', 'CALENDAR:WRITE'])

    def test_exchange_uses_provider_contract(self):
        with patch.object(server, 'post_form', return_value={}) as post:
            server.exchange_code('test-code')
        post.assert_called_once_with(server.TOKEN_URL, {
            'client_id': server.config.CLIENT_ID,
            'client_secret': server.config.CLIENT_SECRET, 'code': 'test-code'})

    def connect(self):
        server.store_connection('u_okafor', {
            'access_token': 'provider-token', 'scope': 'WELLNESS:READ',
            'athlete': {'id': 'i123', 'name': 'Athlete'}})

    def test_token_remains_connected_after_an_hour(self):
        self.connect()
        with patch.object(server.time, 'time', return_value=time.time() + 86400):
            code, body = self.request('/api/intervals/status')
        self.assertEqual(code, 200)
        self.assertTrue(body['connected'])
        self.assertNotIn('access_token', body)
        with patch.object(server, 'intervals_get', return_value=(200, [{'id': 'today'}])):
            self.assertEqual(self.request('/api/intervals/wellness'), (200, [{'id': 'today'}]))

    def test_revocation_clears_token_but_other_errors_do_not(self):
        self.connect()
        for status in (403, 429, 500):
            with patch.object(server, 'intervals_get', side_effect=urllib.error.HTTPError(
                    'local-test', status, 'failure', {}, io.BytesIO())):
                self.assertEqual(self.request('/api/intervals/wellness')[0], status)
            self.assertTrue(self.request('/api/intervals/status')[1]['connected'])
        with patch.object(server, 'intervals_get', side_effect=urllib.error.HTTPError(
                'local-test', 401, 'revoked', {}, io.BytesIO())):
            self.assertEqual(self.request('/api/intervals/wellness')[0], 409)
        self.assertIsNone(server.CONNECTIONS['u_okafor']['access_token'])
        self.assertFalse(self.request('/api/intervals/status')[1]['connected'])
        self.assertEqual(self.request('/api/intervals/wellness')[0], 409)

    def test_callback_without_app_auth_connects_signed_user(self):
        state = server.sign_state('u_rivera')
        token = {'access_token': 'test-token', 'athlete': {'id': 'i456', 'name': 'Rivera'}}
        # Intercept the final browser redirect so the callback's 302 is visible.
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                return None
        opener = urllib.request.build_opener(NoRedirect)
        with patch.object(server, 'exchange_code', return_value=token) as exchange:
            with self.assertRaises(urllib.error.HTTPError) as caught:
                opener.open(self.base + '/api/intervals/callback?' +
                            urllib.parse.urlencode({'code': 'code', 'state': state}))
            self.assertEqual(caught.exception.code, 302)
            self.assertEqual(caught.exception.headers['Location'], '/?connected=1')
            caught.exception.close()
            exchange.assert_called_once_with('code')
        self.assertEqual(server.CONNECTIONS['u_rivera']['athlete_id'], 'i456')
        self.assertNotIn('u_okafor', server.CONNECTIONS)

    def test_invalid_callback_never_exchanges_code(self):
        with patch.object(server, 'exchange_code') as exchange:
            self.assertEqual(self.request('/api/intervals/callback?code=x&state=bad', token=None)[0], 400)
            exchange.assert_not_called()
        state = server.sign_state('u_okafor')
        with patch.object(server.time, 'time', return_value=time.time() + 86400):
            self.assertIsNone(server.verify_state(state))


if __name__ == '__main__':
    unittest.main()
