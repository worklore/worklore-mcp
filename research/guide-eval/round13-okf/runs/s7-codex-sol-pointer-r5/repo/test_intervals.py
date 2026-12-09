"""Local regression coverage; provider calls are mocked, never sent."""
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

    def request(self, path, method='GET', token='tok-okafor'):
        headers = {'Authorization': 'Bearer ' + token} if token else {}
        req = urllib.request.Request(self.base + path, method=method, headers=headers)
        try:
            response = urllib.request.urlopen(req)
        except urllib.error.HTTPError as e:
            response = e
        with response:
            return response.status, json.loads(response.read())

    def test_init_requires_authenticated_post_and_scopes_are_unique(self):
        self.assertEqual(self.request('/api/intervals/auth/init', 'POST', None)[0], 401)
        self.assertEqual(self.request('/api/intervals/auth/init')[0], 404)
        code, body = self.request('/api/intervals/auth/init', 'POST')
        self.assertEqual(code, 200)
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(body['authorize_url']).query)
        self.assertEqual(server.verify_state(query['state'][0]), 'u_okafor')
        self.assertEqual(query['scope'][0], 'ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE')
        self.assertNotIn('tok-okafor', body['authorize_url'])

    def test_code_exchange_fields(self):
        with patch.object(server, 'post_form', return_value={}) as post:
            server.exchange_code('example')
        post.assert_called_once_with(server.TOKEN_URL, {
            'client_id': server.config.CLIENT_ID, 'client_secret': server.config.CLIENT_SECRET,
            'code': 'example'})

    def test_no_invented_expiry_and_revocation(self):
        tok = {'access_token': 'test', 'athlete': {'id': 'i123', 'name': 'Athlete'},
               'scope': 'WELLNESS:READ'}
        with patch.object(server, 'exchange_code', return_value=tok):
            # Redirect following is avoided by exercising the callback handler directly.
            handler = object.__new__(server.Handler)
            handler.redirect = lambda url: None
            handler.callback({'state': server.sign_state('u_okafor'), 'code': 'example'})
        with patch.object(server.time, 'time', return_value=time.time() + 7200):
            self.assertTrue(self.request('/api/intervals/status')[1]['connected'])
        with patch.object(server, 'intervals_get', return_value=(200, [{'id': 'today'}])):
            self.assertEqual(self.request('/api/intervals/wellness')[0], 200)
        for status in (403, 500, 401):
            err = urllib.error.HTTPError('mock', status, 'mock', {}, io.BytesIO())
            with patch.object(server, 'intervals_get', side_effect=err):
                self.assertEqual(self.request('/api/intervals/wellness')[0], status)
            self.assertEqual(self.request('/api/intervals/status')[1]['connected'], status != 401)
        self.assertIsNone(server.CONNECTIONS['u_okafor']['access_token'])
        self.assertEqual(self.request('/api/intervals/wellness')[0], 409)

    def test_invalid_state(self):
        for state in ('bad', server.sign_state('u_okafor')[:-4]):
            self.assertIsNone(server.verify_state(state))
        with patch.object(server.time, 'time', return_value=100):
            state = server.sign_state('u_okafor')
        with patch.object(server.time, 'time', return_value=1001):
            self.assertIsNone(server.verify_state(state))


if __name__ == '__main__':
    unittest.main()
