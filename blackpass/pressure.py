from __future__ import annotations

import threading
import time

from blackpass.config import Settings
from blackpass.state import RuntimeState, utc_now_iso


class PressureMonitor:
    def __init__(self, settings: Settings, state: RuntimeState) -> None:
        self._settings = settings
        self._state = state
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._gpio = None

    def start(self) -> None:
        if not self._settings.pressure_enabled:
            self._state.update(pressure_ok=False, pressure_error="pressure sensor disabled")
            return
        try:
            import RPi.GPIO as GPIO

            self._gpio = GPIO
            self._gpio.setmode(GPIO.BCM)
            self._gpio.setup(self._settings.pressure_gpio_pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
            self._state.update(pressure_ok=True, pressure_error=None)
        except Exception as exc:
            self._state.update(pressure_ok=False, pressure_error=str(exc))
            return

        self._thread = threading.Thread(target=self._run, name="pressure-monitor", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=1)
        if self._gpio:
            self._gpio.cleanup(self._settings.pressure_gpio_pin)

    def _run(self) -> None:
        assert self._gpio is not None
        last_collision: bool | None = None
        bounce_seconds = self._settings.pressure_bounce_ms / 1000

        while not self._stop.is_set():
            raw = bool(self._gpio.input(self._settings.pressure_gpio_pin))
            collision = not raw if self._settings.pressure_active_low else raw
            if collision != last_collision:
                last_collision = collision
                self._state.update(
                    pressure_ok=True,
                    pressure_collision=collision,
                    pressure_changed_at=utc_now_iso(),
                    pressure_error=None,
                )
                if collision:
                    self._state.record_event("collision", "압력 센서 충돌 감지", pin=self._settings.pressure_gpio_pin)
                time.sleep(bounce_seconds)
            else:
                time.sleep(0.02)
