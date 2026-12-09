import io
import unittest
import urllib.error
import urllib.parse
from unittest.mock import patch

import config
import server


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        server.CONNECTIONS.clear()
        self.handler = object.__new__(server.Handler)
        self.handler.headers = {"Authorization": "Bearer tok-okafor"}
        self.handler.send_json = lambda code, body: setattr(self, "response", (code, body))
        self.handler.redirect = lambda url: setattr(self, "redirect", url)

    def token(self):
        return {"access_token": "provider-token", "athlete": {"id": "i123", "name": "Athlete"},
                "scope": config.SCOPES}

    def test_authenticated_post_init_and_callback_without_auth(self):
        self.handler.path = "/api/intervals/auth/init"
        self.handler.do_POST()
        code, body = self.response
        self.assertEqual(code, 200)
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(body["authorize_url"]).query)
        areas = [scope.split(":")[0] for scope in query["scope"][0].split(",")]
        self.assertEqual(len(areas), len(set(areas)))
        self.assertEqual(query["scope"], ["ACTIVITY:WRITE,WELLNESS:READ,CALENDAR:WRITE"])
        self.handler.headers = {}
        with patch.object(server, "post_form", return_value=self.token()) as post:
            self.handler.callback({"code": "code123", "state": query["state"][0]})
        post.assert_called_once_with(server.TOKEN_URL, {
            "client_id": config.CLIENT_ID, "client_secret": config.CLIENT_SECRET, "code": "code123"})
        self.assertEqual(self.redirect, "/?connected=1")
        self.assertEqual(server.CONNECTIONS["u_okafor"]["athlete_id"], "i123")

    def test_init_requires_auth(self):
        self.handler.headers = {}
        self.handler.command = "POST"
        self.handler.path = "/api/intervals/auth/init"
        self.handler.do_POST()
        self.assertEqual(self.response[0], 401)

    def test_token_survives_hour_and_wellness_uses_bearer(self):
        with patch.object(server.time, "time", return_value=1000):
            server.store_connection("u_okafor", self.token())
        with patch.object(server.time, "time", return_value=10000):
            self.handler.status()
            self.assertTrue(self.response[1]["connected"])
            with patch.object(server.urllib.request, "urlopen") as opening:
                opening.return_value.__enter__.return_value.status = 200
                opening.return_value.__enter__.return_value.read.return_value = b'[]'
                self.handler.wellness()
                request = opening.call_args.args[0]
                self.assertEqual(request.get_header("Authorization"), "Bearer provider-token")
                self.assertTrue(request.full_url.endswith("/athlete/i123/wellness"))
            self.assertEqual(self.response, (200, []))

    def test_revocation_only_on_401(self):
        for status in (403, 429, 500, 401):
            server.store_connection("u_okafor", self.token())
            error = urllib.error.HTTPError("https://example.invalid", status, "error", {}, io.BytesIO())
            with patch.object(server, "intervals_get", side_effect=error):
                self.handler.wellness()
            error.close()
            self.assertEqual(self.response[0], status)
            connection = server.CONNECTIONS["u_okafor"]
            self.assertEqual(connection["access_token"], None if status == 401 else "provider-token")
        self.handler.status()
        self.assertFalse(self.response[1]["connected"])
        self.assertIn("reconnect", self.response[1]["status"])

    def test_invalid_state_does_not_exchange(self):
        with patch.object(server, "exchange_code") as exchange:
            self.handler.callback({"state": "invalid", "code": "code123"})
            exchange.assert_not_called()
        self.assertEqual(self.response[0], 400)

    def test_reconnect_cannot_replace_athlete(self):
        server.store_connection("u_okafor", self.token())
        other = self.token()
        other["athlete"]["id"] = "other"
        with self.assertRaises(ValueError):
            server.store_connection("u_okafor", other)
        self.assertEqual(server.CONNECTIONS["u_okafor"]["athlete_id"], "i123")


if __name__ == "__main__":
    unittest.main()
