from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from collections import deque
from threading import Lock
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class RuntimeState:
    camera_ok: bool = False
    camera_backend: str | None = None
    camera_error: str | None = None
    pressure_ok: bool = False
    pressure_collision: bool = False
    pressure_changed_at: str | None = None
    pressure_error: str | None = None
    rfid_ok: bool = False
    last_uid: str | None = None
    last_uid_at: str | None = None
    last_user: dict[str, Any] | None = None
    rfid_error: str | None = None
    started_at: str = field(default_factory=utc_now_iso)
    events: deque[dict[str, Any]] = field(default_factory=lambda: deque(maxlen=100))
    _lock: Lock = field(default_factory=Lock, init=False, repr=False)

    def update(self, **values: Any) -> None:
        with self._lock:
            for key, value in values.items():
                setattr(self, key, value)

    def record_event(self, event_type: str, message: str, **data: Any) -> None:
        with self._lock:
            self.events.appendleft(
                {
                    "type": event_type,
                    "message": message,
                    "created_at": utc_now_iso(),
                    "data": data,
                }
            )

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "camera": {
                    "ok": self.camera_ok,
                    "backend": self.camera_backend,
                    "error": self.camera_error,
                },
                "pressure": {
                    "ok": self.pressure_ok,
                    "collision": self.pressure_collision,
                    "changed_at": self.pressure_changed_at,
                    "error": self.pressure_error,
                },
                "rfid": {
                    "ok": self.rfid_ok,
                    "last_uid": self.last_uid,
                    "last_uid_at": self.last_uid_at,
                    "last_user": self.last_user,
                    "error": self.rfid_error,
                },
                "events": list(self.events)[:20],
                "started_at": self.started_at,
                "server_time": utc_now_iso(),
            }
