"""Serve only the production dashboard, with temporary storage and a scripted clock."""

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from socketserver import ThreadingMixIn
from threading import Thread
from unittest.mock import Mock
from wsgiref.simple_server import WSGIServer, make_server

from deepwork.blocking.hosts_blocker import DryRunBlocker
from deepwork.config import Config
from deepwork.runtime_status import RuntimeStatus
from deepwork.state import SessionState
from deepwork.storage import ResultsStore
from deepwork.webui.app import create_app


TOPIC = "Fix quoted commas in the CSV importer"
PRESET = "Importer maintainers"
GOAL = "Watch a CSV quoting tutorial"
START = datetime(2026, 1, 14, 9)


class PreviewServer(ThreadingMixIn, WSGIServer):
    """Keep an idle browser connection from blocking other requests or shutdown."""

    daemon_threads = True


class DemoSession:
    """Keep normal form processing and session accounting behind the pictures."""

    def __init__(self, storage):
        self.now = START
        self.state = SessionState(project_allowlists={PRESET: ["telegram"]})
        self.blocker = DryRunBlocker()
        self.runtime = RuntimeStatus({
            "monitor": Config.capture_interval_s,
            "enforcer": Config.kill_interval_s,
            "agent_watch": Config.agent_check_interval_s,
        }, now_fn=lambda: self.now)
        self.runtime.start()
        # Routes queue their usual feedback. There is deliberately no delivery worker.
        self.app = create_app(
            self.state, self.blocker, ResultsStore(storage), messages=None, speech=None,
            goal_access_feedback=Mock(spec=["wake"]), runtime_snapshot=self.runtime.snapshot,
            now_fn=lambda: self.now,
        )

    def at(self, page, minutes):
        """Synchronize the fixture and the browser's displayed clock to the story."""
        self.now = START + timedelta(minutes=minutes)
        page.clock.set_fixed_time(self.now.replace(tzinfo=timezone.utc))

    def verdict(self, productive, reason, observed):
        """Stand in for vision at the point where a verdict enters the timeline."""
        self.state.record_verdict(
            productive, Config.capture_interval_s // 60, observed, reason, now=self.now,
        )
        model_status = "productive" if productive else "unproductive"
        # Match Scheduler._monitor_tick's returned telemetry keys verbatim.
        self.runtime.mark_finished("monitor", {
            "status": model_status,
            "model_status": model_status,
            "verdict_id": self.state.last_verdict["verdict_id"],
            "verdict_ts": self.now.isoformat(),
        })

    def watcher(self, busy):
        """Publish a scripted watcher observation and apply its dry website policy."""
        changed = self.state.set_agent_busy(busy)
        self.state.reconcile_enforcement(self.blocker)
        # Match Scheduler._finish_agent_watch_tick's "working" / "idle" status values.
        self.runtime.mark_finished(
            "agent_watch",
            {"status": "working" if busy else "idle", "changed": changed},
        )

    @contextmanager
    def serve(self):
        """Serve the Flask WSGI application on an ephemeral loopback port.

        https://docs.python.org/3/library/wsgiref.html#module-wsgiref.simple_server
        """
        with make_server("127.0.0.1", 0, self.app, server_class=PreviewServer) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                yield f"http://127.0.0.1:{server.server_port}/"
            finally:
                server.shutdown()
                thread.join()
