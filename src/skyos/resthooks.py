"""Bounded SQLite outbox for operator-configured HTTPS webhooks."""
import hashlib
import hmac
import json
import os
import re
import sqlite3
import time
import uuid
from contextlib import closing
from http.client import HTTPSConnection, HTTPException
from logging import getLogger
from urllib.parse import urlsplit


def deliver(url, secret, event_id, body):
    target = urlsplit(url)
    timestamp = str(int(time.time()))
    signed = f"{timestamp}.{event_id}.".encode() + body
    signature = hmac.new(secret.encode(), signed, hashlib.sha256).hexdigest()
    conn = HTTPSConnection(target.hostname, target.port, timeout=8)
    try:
        path = target.path or "/"
        if target.query:
            path += "?" + target.query
        conn.request("POST", path, body, {
            "Content-Type": "application/json",
            "X-SkyOS-Id": event_id,
            "X-SkyOS-Time": timestamp,
            "X-SkyOS-Signature": "sha256=" + signature,
        })
        return conn.getresponse().status
    finally:
        conn.close()


class RestHooks:
    @classmethod
    def from_env(cls):
        config = os.getenv("SKYOS_HOOK_ROUTES")
        if not config:
            return None
        return cls(os.environ["SKYOS_HOOK_DB"], os.environ["SKYOS_HOOK_TOKEN"],
                   json.loads(config))

    def __init__(self, path, token, routes, capacity=500):
        if not path or path == ":memory:" or not isinstance(routes, dict) or not token.isascii() or len(token) < 32 or not routes:
            raise ValueError("Invalid RestHook configuration")
        for name, cfg in routes.items():
            url = urlsplit(cfg["url"])
            if (not re.fullmatch(r"[a-z0-9_-]{1,48}", name) or url.scheme != "https"
                    or not url.hostname or not cfg["url"].isascii() or url.port == 0 or url.username is not None or url.fragment
                    or not isinstance(cfg["secret"], str) or len(cfg["secret"]) < 32
                    or token == cfg["secret"]):
                raise ValueError("Invalid webhook route")
        self.path, self.token, self.routes, self.capacity = path, token, routes, capacity
        with closing(self.connect()) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS hook_events (
                id TEXT PRIMARY KEY, route TEXT, destination TEXT, body BLOB,
                status TEXT, attempts INTEGER, due REAL)""")
            db.execute("CREATE INDEX IF NOT EXISTS hook_due ON hook_events(status,due)")

    def connect(self):
        return sqlite3.connect(self.path, timeout=2)

    def enqueue(self, name, body):
        event_id = uuid.uuid4().hex
        destination = hashlib.sha256(self.routes[name]["url"].encode()).hexdigest()
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("DELETE FROM hook_events WHERE status IN ('sent','failed') AND due < ?",
                       (time.time() - 86400,))
            if db.execute("SELECT count(*) FROM hook_events WHERE status IN ('queued','sending')").fetchone()[0] >= self.capacity:
                return None
            db.execute("INSERT INTO hook_events VALUES (?,?,?,?, 'queued',0,?)",
                       (event_id, name, destination, body, time.time()))
        return event_id

    def status(self, event_id):
        with closing(self.connect()) as db:
            row = db.execute("SELECT status,attempts FROM hook_events WHERE id=?", (event_id,)).fetchone()
        return {"status": row[0], "attempts": row[1]} if row else None

    def process_one(self):
        now = time.time()
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("""SELECT id,route,destination,body,attempts FROM hook_events
                WHERE status IN ('queued','sending') AND due<=? ORDER BY due LIMIT 1""", (now,)).fetchone()
            if not row:
                return False
            event_id, name, destination, body, attempts = row
            attempts += 1
            db.execute("UPDATE hook_events SET status='sending',attempts=?,due=? WHERE id=?",
                       (attempts, now + 60, event_id))
        cfg = self.routes.get(name)
        code = 410
        if cfg and hashlib.sha256(cfg["url"].encode()).hexdigest() == destination:
            try:
                code = deliver(cfg["url"], cfg["secret"], event_id, body)
            except (OSError, ValueError, HTTPException):
                code = 503
        if 200 <= code < 300:
            status = "sent"
        elif attempts < 5 and (code in (408, 429) or code >= 500):
            status = "queued"
        else:
            status = "failed"
        delay = 2 ** attempts if status == "queued" else 0
        with closing(self.connect()) as db, db:
            db.execute("""UPDATE hook_events SET status=?,due=?,body=?
                WHERE id=? AND attempts=?""",
                (status, time.time() + delay, body if delay else None, event_id, attempts))
        return True

    def work(self, stop):
        while not stop.is_set():
            try:
                if self.process_one():
                    continue
            except sqlite3.Error:
                getLogger(__name__).error("RestHook queue unavailable")
                stop.wait(2)
            stop.wait(0.5)

    def handle(self, request, name):
        auth = request.headers.get("Authorization", "")
        if not auth.isascii() or not hmac.compare_digest(auth, "Bearer " + self.token):
            return {"error": "unauthorized"}, 401
        if request.command == "GET":
            info = self.status(name)
            return (info, 200) if info else ({"error": "unknown event"}, 404)
        if name not in self.routes:
            return {"error": "unknown route"}, 404
        if request.headers.get_content_type() != "application/json":
            return {"error": "expected application/json"}, 415
        sizes = request.headers.get_all("Content-Length", [])
        if ("Transfer-Encoding" in request.headers or len(sizes) != 1
                or not re.fullmatch("[0-9]{1,8}", sizes[0])):
            return {"error": "invalid length"}, 400
        size = int(sizes[0])
        if size > 65536:
            return {"error": "payload too large"}, 413
        request.connection.settimeout(10)
        try:
            body = request.rfile.read(size)
            if len(body) != size or not isinstance(json.loads(body.decode("utf8"), parse_constant=reject), dict):
                raise ValueError
        except (ValueError, RecursionError, TimeoutError):
            return {"error": "invalid JSON object"}, 400
        event_id = self.enqueue(name, body)
        if not event_id:
            return {"error": "queue full"}, 429
        return {"id": event_id, "status": "queued"}, 202


def reject(value):
    raise ValueError(value)
