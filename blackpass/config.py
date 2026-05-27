from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


def _bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return int(value)


def _float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return float(value)


@dataclass(frozen=True)
class Settings:
    app_host: str
    app_port: int
    app_debug: bool
    camera_backend: str
    camera_width: int
    camera_height: int
    camera_fps: int
    camera_jpeg_quality: int
    opencv_camera_index: int
    pressure_enabled: bool
    pressure_gpio_pin: int
    pressure_active_low: bool
    pressure_bounce_ms: int
    rfid_enabled: bool
    rfid_poll_interval: float
    rfid_users_file: str

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()
        return cls(
            app_host=os.getenv("APP_HOST", "0.0.0.0"),
            app_port=_int("APP_PORT", 5000),
            app_debug=_bool("APP_DEBUG", False),
            camera_backend=os.getenv("CAMERA_BACKEND", "auto").strip().lower(),
            camera_width=_int("CAMERA_WIDTH", 640),
            camera_height=_int("CAMERA_HEIGHT", 480),
            camera_fps=_int("CAMERA_FPS", 20),
            camera_jpeg_quality=_int("CAMERA_JPEG_QUALITY", 80),
            opencv_camera_index=_int("OPENCV_CAMERA_INDEX", 0),
            pressure_enabled=_bool("PRESSURE_ENABLED", True),
            pressure_gpio_pin=_int("PRESSURE_GPIO_PIN", 17),
            pressure_active_low=_bool("PRESSURE_ACTIVE_LOW", False),
            pressure_bounce_ms=_int("PRESSURE_BOUNCE_MS", 80),
            rfid_enabled=_bool("RFID_ENABLED", True),
            rfid_poll_interval=_float("RFID_POLL_INTERVAL", 0.2),
            rfid_users_file=os.getenv("RFID_USERS_FILE", "data/users.json"),
        )
