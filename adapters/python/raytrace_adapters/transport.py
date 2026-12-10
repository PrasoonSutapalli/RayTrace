"""Minimal host-side transport contract implemented by each sandbox provider."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class HostCommandResult:
    exit_code: int
    stdout: str
    stderr: str


class SandboxTransport(Protocol):
    """Thin adapter surface connecting MicroVMRecorder to any Linux microVM sandbox."""

    provider: str
    sandbox_id: str

    def run_host(self, command: str, *, as_root: bool = True, timeout: int = 180) -> HostCommandResult:
        """Execute a command on the sandbox VM outside the gVisor container."""
        ...

    def read_bytes(self, path: str) -> bytes:
        """Read a file from the sandbox VM (used to fetch runtime.db/evidence)."""
        ...

    def write_bytes(self, path: str, data: bytes) -> None:
        """Write a file on the sandbox VM."""
        ...
