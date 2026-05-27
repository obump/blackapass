from __future__ import annotations

import threading
import time

from blackpass.config import Settings
from blackpass.state import RuntimeState, utc_now_iso
from blackpass.users import UserDirectory


class RFIDReader:
    def __init__(self, settings: Settings, state: RuntimeState) -> None:
        self._settings = settings
        self._state = state
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._reader = None
        self._users = UserDirectory(settings.rfid_users_file)

    def start(self) -> None:
        if not self._settings.rfid_enabled:
            self._state.update(rfid_ok=False, rfid_error="RFID disabled")
            return
        try:
            from mfrc522 import SimpleMFRC522

            self._reader = SimpleMFRC522()
            self._state.update(rfid_ok=True, rfid_error=None)
        except Exception as exc:
            self._state.update(rfid_ok=False, rfid_error=str(exc))
            return

        self._thread = threading.Thread(target=self._run, name="rfid-reader", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=1)

    def _run(self) -> None:
        assert self._reader is not None
        last_uid: str | None = None

        while not self._stop.is_set():
            try:
                uid, _text = self._reader.read_no_block()
                if uid:
                    uid_text = str(uid)
                    if uid_text != last_uid:
                        last_uid = uid_text
                        user = self._users.find_by_uid(uid_text)
                        self._state.update(
                            rfid_ok=True,
                            last_uid=uid_text,
                            last_uid_at=utc_now_iso(),
                            last_user=user,
                            rfid_error=None,
                        )
                        self._state.record_event(
                            "rfid",
                            "RFID 태그 인식",
                            uid=uid_text,
                            user=user,
                        )
                time.sleep(self._settings.rfid_poll_interval)
            except Exception as exc:
                self._state.update(rfid_ok=False, rfid_error=str(exc))
                time.sleep(1)
