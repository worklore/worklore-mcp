import io
import unittest
import urllib.error
import urllib.parse
from unittest.mock import Mock, patch

import config
import server


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        server.CONNECTIONS.clear()
        self.handler = object.__new__(server.Handler)
        self.handler.headers = {'Authorization': 'Bearer tok-okafor'}
        self.handler.send_json = Mock()
        self.handler.redirect = Mock()
        self.handler.log_message = Mock()
        self.handler.command = 'POST'
        self.handler.path = '/api/intervals/auth/init'
        self.token = {'access_token': 'provider-token', 'scope': config.SCOPES,
                      'athlete': {'id': 'i123', 'name': 'Athlete'}}

    def test_authenticated_init_and_callback(self):
        self.handler.do_POST()
        code, body = self.handler.send_json.call_args.args
        self.assertEqual(code, 200)
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(body['authorize_url']).query)
        self.assertEqual(query['scope'], ['ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE'])
        self.assertEqual(query['redirect_uri'], [config.REDIRECT_URI])
        self.handler.headers = {}  # Provider callback has no SPA bearer header.
        with patch('server.post_form', return_value=self.token) as post:
            self.handler.callback({'state': query['state'][0], 'code': 'auth-code'})
        post.assert_called_once_with(server.TOKEN_URL, {
            'client_id': config.CLIENT_ID, 'client_secret': config.CLIENT_SECRET,
            'code': 'auth-code'})
        self.handler.redirect.assert_called_once_with('/?connected=1')
        with patch('server.time.time', return_value=10**12):
            self.handler.headers = {'Authorization': 'Bearer tok-okafor'}
            self.handler.status()
        self.assertTrue(self.handler.send_json.call_args.args[1]['connected'])
        self.assertEqual(server.CONNECTIONS['u_okafor']['access_token'], 'provider-token')

    def test_init_requires_auth(self):
        self.handler.headers = {}
        self.handler.do_POST()
        self.assertEqual(self.handler.send_json.call_args.args[0], 401)
        self.handler.redirect.assert_not_called()

    def test_invalid_state_does_not_exchange(self):
        for state in ['bad', server.sign_state('u_okafor')[:-5]]:
            with patch('server.exchange_code') as exchange:
                self.handler.callback({'state': state, 'code': 'code'})
                exchange.assert_not_called()
                self.assertEqual(self.handler.send_json.call_args.args[0], 400)
        with patch('server.time.time', return_value=1000):
            state = server.sign_state('u_okafor')
        with patch('server.time.time', return_value=2000):
            self.assertIsNone(server.verify_state(state))

    def test_revocation_clears_token_but_other_errors_preserve_it(self):
        for status in [403, 429, 500, 401]:
            server.store_connection('u_okafor', self.token)
            error = urllib.error.HTTPError('local-mock', status, 'failure', {}, io.BytesIO())
            with patch('server.intervals_get', side_effect=error):
                self.handler.wellness()
            connection = server.CONNECTIONS['u_okafor']
            self.assertEqual(connection['access_token'], None if status == 401 else 'provider-token')
        self.handler.status()
        self.assertFalse(self.handler.send_json.call_args.args[1]['connected'])

    def test_account_switch_rejected_until_disconnect(self):
        server.store_connection('u_okafor', self.token)
        other = dict(self.token, athlete={'id': 'i456'})
        with self.assertRaises(ValueError):
            server.store_connection('u_okafor', other)
        self.assertEqual(server.CONNECTIONS['u_okafor']['athlete_id'], 'i123')
        self.handler.path = '/api/intervals/disconnect'
        self.handler.do_POST()
        server.store_connection('u_okafor', other)
        self.assertEqual(server.CONNECTIONS['u_okafor']['athlete_id'], 'i456')


if __name__ == '__main__':
    unittest.main()
