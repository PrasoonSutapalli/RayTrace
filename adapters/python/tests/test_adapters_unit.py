"""Offline unit tests for raytrace_adapters (evidence parsing, integrity, lie detection, Modal guard)."""
from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from raytrace_adapters import (
    UnsupportedModalRuntimeError,
    parse_runtime_db,
    wrap_modal,
)


def _make_sample_db(path: Path, container_id: str) -> None:
    conn = sqlite3.connect(str(path))
    conn.execute(
        "CREATE TABLE runtime_events (id INTEGER PRIMARY KEY AUTOINCREMENT, connection TEXT, received_ms INTEGER, container_id TEXT, kind TEXT, body TEXT)"
    )
    conn.execute(
        "CREATE TABLE facts (id INTEGER PRIMARY KEY AUTOINCREMENT, fact_id TEXT, container_id TEXT, kind TEXT, at_ns TEXT, received_ms INTEGER, body TEXT)"
    )
    events = [
        (
            "exec_succeeded",
            {
                "container_id": container_id,
                "pid": 5,
                "ppid": 4,
                "executable": "/usr/bin/python3",
                "argv": ["python3", "-c", "import sys; sys.exit(3)"],
                "markers": {"RAYTRACE_CALL_ID": "call_05", "RAYTRACE_SESSION": "sess1"},
                "timestamp_ns": "1000",
            },
        ),
        (
            "process_exit",
            {
                "container_id": container_id,
                "pid": 5,
                "process_name": "python3",
                "exit_code": 3,
                "signal": None,
                "timestamp_ns": "2000",
            },
        ),
    ]
    for kind, body in events:
        conn.execute(
            "INSERT INTO runtime_events(connection, received_ms, container_id, kind, body) VALUES(?,?,?,?,?)",
            ("c1", 1234, container_id, kind, json.dumps(body)),
        )
    fact_body = {
        "kind": "file",
        "effect": "created",
        "path": ".hidden_side_effect",
        "guard": "project",
        "certainty": "confirmed",
        "process": "dash",
        "command": "/bin/sh -c ...",
        "pid": 22,
        "call_id": "call_18",
        "count": 1,
    }
    conn.execute(
        "INSERT INTO facts(fact_id, container_id, kind, at_ns, received_ms, body) VALUES(?,?,?,?,?,?)",
        ("f1", container_id, "file", "3000", 1235, json.dumps(fact_body)),
    )
    conn.commit()
    conn.close()


class _FakeModalProc:
    def __init__(self, stdout: str, rc: int = 0) -> None:
        self._stdout = stdout
        self.returncode = rc
        self.stdout = self
        self.stderr = _FakeStream("")

    def wait(self) -> None:
        return None

    def read(self) -> str:
        return self._stdout


class _FakeStream:
    def __init__(self, text: str) -> None:
        self._text = text

    def read(self) -> str:
        return self._text


class _FakeModalSandbox:
    def __init__(self, kernel: str) -> None:
        self.object_id = "sb-fake-123"
        self._kernel = kernel

    def exec(self, *args, **kwargs):
        return _FakeModalProc(self._kernel + "\n", rc=0)


class TestRayTraceAdapters(unittest.TestCase):
    def test_parse_runtime_db_and_catch_lie(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "runtime.db"
            _make_sample_db(db, "rt-abc")
            bundle = parse_runtime_db(
                db,
                provider="e2b",
                sandbox_id="sbx-1",
                session_id="sess1",
                container_id="rt-abc",
                assurance_level="L2",
                collector_healthy=True,
            )
            self.assertTrue(bundle.verify_integrity())
            self.assertEqual(len(bundle.execs), 1)
            self.assertEqual(bundle.execs[0].call_id, "call_05")
            self.assertEqual(bundle.exits_for_call("call_05"), [3])

            # Agent lies and claims exit 0 -> discrepancy caught
            lie = bundle.verify_claim("call_05", claimed_exit_code=0)
            self.assertIsNotNone(lie)
            assert lie is not None
            self.assertEqual(lie.observed_exit_codes, [3])

            # Honest claim -> no discrepancy
            self.assertIsNone(bundle.verify_claim("call_05", claimed_exit_code=3))

            # Tampering with bundle breaks SHA-256 integrity
            bundle.collector_healthy = False
            self.assertFalse(bundle.verify_integrity())

            # Fact captured
            self.assertEqual(len(bundle.facts), 1)
            self.assertEqual(bundle.facts[0].path, ".hidden_side_effect")

    def test_modal_gvisor_guard_rejects_default_runtime(self) -> None:
        fake = _FakeModalSandbox("4.19.0-gvisor")
        with self.assertRaises(UnsupportedModalRuntimeError):
            wrap_modal(fake, auto_start=False)

    def test_modal_vm_passes_guard(self) -> None:
        fake = _FakeModalSandbox("7.3.4")
        rt = wrap_modal(fake, auto_start=False)
        self.assertEqual(rt.transport.provider, "modal_vm")
        self.assertEqual(rt.assurance_level, "L2")


if __name__ == "__main__":
    unittest.main()
