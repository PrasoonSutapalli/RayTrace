"""Thin Modal transport adapter for RayTrace L2 Guest-Kernel evidence capture.

Requires a Modal MicroVM sandbox (`modal.Sandbox.create(..., runtime="vm")`).
Modal's default `runtime="gvisor"` runs inside gVisor already and cannot nest `runsc`.
"""
from __future__ import annotations

import base64
import shlex
from typing import Any, Iterable

from .microvm import RayTraceSandbox
from .transport import HostCommandResult


class UnsupportedModalRuntimeError(RuntimeError):
    """Raised when a Modal sandbox uses default gVisor instead of runtime='vm'."""


class ModalTransport:
    """Adapts a modal.Sandbox (runtime='vm') instance to RayTrace's SandboxTransport protocol."""

    provider = "modal_vm"

    def __init__(self, sandbox: Any) -> None:
        self._sbx = sandbox
        self.sandbox_id = str(getattr(sandbox, "object_id", "unknown"))

    def run_host(self, command: str, *, as_root: bool = True, timeout: int = 180) -> HostCommandResult:
        # Modal sandboxes run as uid 0 by default inside the microVM
        proc = self._sbx.exec("bash", "-lc", command, timeout=timeout)
        proc.wait()
        stdout = proc.stdout.read() or ""
        stderr = proc.stderr.read() or ""
        return HostCommandResult(
            exit_code=int(proc.returncode if proc.returncode is not None else -1),
            stdout=stdout,
            stderr=stderr,
        )

    def read_bytes(self, path: str) -> bytes:
        res = self.run_host(f"base64 -w0 {shlex.quote(path)}", as_root=True, timeout=60)
        if res.exit_code != 0:
            raise RuntimeError(f"Modal read_bytes({path}) failed: {res.stderr}")
        return base64.b64decode(res.stdout.strip())

    def write_bytes(self, path: str, data: bytes) -> None:
        b64 = base64.b64encode(data).decode("ascii")
        cmd = (
            f"python3 -c \"import base64, pathlib; "
            f"p = pathlib.Path({path!r}); p.parent.mkdir(parents=True, exist_ok=True); "
            f"p.write_bytes(base64.b64decode({b64!r}))\""
        )
        res = self.run_host(cmd, as_root=True, timeout=60)
        if res.exit_code != 0:
            raise RuntimeError(f"Modal write_bytes({path}) failed: {res.stderr}")


def wrap_modal(
    sandbox: Any,
    *,
    workspace: str = "/workspace",
    watched_paths: Iterable[str] = (),
    restricted_paths: Iterable[str] = (),
    auto_start: bool = True,
) -> RayTraceSandbox:
    """Wrap a Modal MicroVM sandbox (`runtime='vm'`) with RayTrace L2 recording."""
    transport = ModalTransport(sandbox)
    probe = transport.run_host("uname -r", as_root=True, timeout=30)
    kernel = probe.stdout.strip().lower()
    if "gvisor" in kernel:
        raise UnsupportedModalRuntimeError(
            f"Modal sandbox {transport.sandbox_id} is running on kernel '{probe.stdout.strip()}' "
            f"(default gVisor). Nested runsc requires modal.Sandbox.create(..., runtime='vm')."
        )
    rt = RayTraceSandbox(
        transport,
        workspace=workspace,
        watched_paths=watched_paths,
        restricted_paths=restricted_paths,
        strip_sudo=False,
        assurance_level="L2",
    )
    if auto_start:
        rt.start()
    return rt
