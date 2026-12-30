import json
import sqlite3
import sys
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app
from skyos.resthooks import RestHooks


class HookTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = str(Path(tmp.name) / "events.db")
        self.config = {"report": {"url": "https://example.invalid/in", "secret": "s"*32}}
        self.token = "t"*32
        self.queue = RestHooks(self.path, self.token, self.config, capacity=1)

    def test_api(self):
        with patch.dict("os.environ", {"SKYOS_HOOK_ROUTES": json.dumps(self.config),
                                       "SKYOS_HOOK_TOKEN": self.token, "SKYOS_HOOK_DB": self.path}):
            server = app.create_server(port=0)
        self.addCleanup(server.server_close)
        server.hooks = self.queue
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)

        def call(name="hooks/report", body=b"{}", token=self.token):
            conn = HTTPConnection(*server.server_address, timeout=3)
            try:
                conn.request("GET" if body is None else "POST", "/api/v1/" + name, body,
                             {"Authorization": "Bearer " + token, "Content-Type": "application/json"})
                reply = conn.getresponse()
                return reply.status, json.loads(reply.read())
            finally:
                conn.close()

        self.assertEqual(call(token="bad")[0], 401)
        self.assertEqual(call("hooks/unlisted")[0], 404)
        self.assertEqual(call(body=b"x"*65537)[0], 413)
        self.assertEqual(call(body=b'{"test":NaN}')[0], 400)
        code, result = call()
        self.assertEqual(code, 202)
        self.assertEqual(call()[0], 429)
        self.assertEqual(call("events/" + result["id"], None)[1]["status"], "queued")

    @patch("skyos.resthooks.deliver", side_effect=[503, 204])
    def test_retry_after_restart(self, send):
        event = self.queue.enqueue("report", b"{}")
        self.queue.process_one()
        self.assertEqual(self.queue.status(event)["status"], "queued")
        with sqlite3.connect(self.path) as db:
            db.execute("UPDATE hook_events SET due=0")
        db.close()
        RestHooks(self.path, self.token, self.config).process_one()
        self.assertEqual(self.queue.status(event), {"status": "sent", "attempts": 2})
        self.assertEqual(send.call_args_list[0], send.call_args_list[1])

    @patch("skyos.resthooks.deliver")
    def test_changed_destination(self, send):
        event = self.queue.enqueue("report", b"{}")
        self.config["report"]["url"] = "https://other.invalid/"
        self.queue.process_one()
        send.assert_not_called()
        self.assertEqual(self.queue.status(event)["status"], "failed")

    @patch("skyos.resthooks.HTTPSConnection")
    def test_signed_no_redirect(self, client):
        conn = client.return_value
        conn.getresponse.return_value.status = 302
        event = self.queue.enqueue("report", b"{}")
        self.queue.process_one()
        self.assertEqual(self.queue.status(event)["status"], "failed")
        conn.request.assert_called_once()
        headers = conn.request.call_args.args[3]
        self.assertEqual(headers["X-SkyOS-Id"], event)
        self.assertRegex(headers["X-SkyOS-Signature"], "^sha256=[a-f0-9]{64}$")
        self.assertNotIn("Authorization", headers)

    @patch("skyos.resthooks.deliver", return_value=503)
    def test_exhausted(self, send):
        event = self.queue.enqueue("report", b"{}")
        for _ in range(5):
            with sqlite3.connect(self.path) as db:
                db.execute("UPDATE hook_events SET due=0")
            db.close()
            self.queue.process_one()
        self.assertFalse(self.queue.process_one())
        self.assertEqual(send.call_count, 5)
        self.assertEqual(self.queue.status(event), {"status": "failed", "attempts": 5})

    def test_no_http(self):
        self.config["report"]["url"] = "http://example.invalid/"
        with self.assertRaises(ValueError):
            RestHooks(self.path, self.token, self.config)
