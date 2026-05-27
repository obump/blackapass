from __future__ import annotations

import time
from abc import ABC, abstractmethod
from threading import Lock

import cv2

from blackpass.config import Settings
from blackpass.state import RuntimeState


class Camera(ABC):
    @abstractmethod
    def get_jpeg(self) -> bytes:
        raise NotImplementedError

    def close(self) -> None:
        pass


class Picamera2Camera(Camera):
    def __init__(self, settings: Settings, state: RuntimeState) -> None:
        from picamera2 import Picamera2

        self._state = state
        self._quality = settings.camera_jpeg_quality
        self._camera = Picamera2()
        config = self._camera.create_video_configuration(
            main={
                "size": (settings.camera_width, settings.camera_height),
                "format": "RGB888",
            },
            controls={"FrameRate": settings.camera_fps},
        )
        self._camera.configure(config)
        self._camera.start()
        self._lock = Lock()
        self._state.update(camera_ok=True, camera_backend="picamera2", camera_error=None)

    def get_jpeg(self) -> bytes:
        with self._lock:
            frame = self._camera.capture_array()
        ok, encoded = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, self._quality])
        if not ok:
            raise RuntimeError("failed to encode picamera2 frame")
        return encoded.tobytes()

    def close(self) -> None:
        self._camera.close()


class OpenCVCamera(Camera):
    def __init__(self, settings: Settings, state: RuntimeState) -> None:
        self._state = state
        self._quality = settings.camera_jpeg_quality
        self._capture = cv2.VideoCapture(settings.opencv_camera_index)
        self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, settings.camera_width)
        self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, settings.camera_height)
        self._capture.set(cv2.CAP_PROP_FPS, settings.camera_fps)
        if not self._capture.isOpened():
            raise RuntimeError("OpenCV camera could not be opened")
        self._lock = Lock()
        self._state.update(camera_ok=True, camera_backend="opencv", camera_error=None)

    def get_jpeg(self) -> bytes:
        with self._lock:
            ok, frame = self._capture.read()
        if not ok:
            raise RuntimeError("failed to read OpenCV camera frame")
        ok, encoded = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, self._quality])
        if not ok:
            raise RuntimeError("failed to encode OpenCV frame")
        return encoded.tobytes()

    def close(self) -> None:
        self._capture.release()


class PlaceholderCamera(Camera):
    def __init__(self, settings: Settings, state: RuntimeState, reason: str) -> None:
        self._settings = settings
        self._state = state
        self._reason = reason
        self._state.update(camera_ok=False, camera_backend="placeholder", camera_error=reason)

    def get_jpeg(self) -> bytes:
        width = self._settings.camera_width
        height = self._settings.camera_height
        image = self._blank_frame(width, height)
        lines = [
            "BLACKPASS",
            "Camera unavailable",
            self._reason[:64],
            time.strftime("%Y-%m-%d %H:%M:%S"),
        ]
        y = max(36, height // 3)
        for line in lines:
            cv2.putText(
                image,
                line,
                (24, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (240, 240, 240),
                2,
                cv2.LINE_AA,
            )
            y += 34
        ok, encoded = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if not ok:
            raise RuntimeError("failed to encode placeholder frame")
        return encoded.tobytes()

    @staticmethod
    def _blank_frame(width: int, height: int):
        import numpy as np

        image = np.zeros((height, width, 3), dtype=np.uint8)
        image[:, :] = (26, 30, 36)
        return image


def create_camera(settings: Settings, state: RuntimeState) -> Camera:
    errors: list[str] = []
    if settings.camera_backend in {"auto", "picamera2"}:
        try:
            return Picamera2Camera(settings, state)
        except Exception as exc:
            errors.append(f"picamera2: {exc}")
            if settings.camera_backend == "picamera2":
                return PlaceholderCamera(settings, state, "; ".join(errors))

    if settings.camera_backend in {"auto", "opencv"}:
        try:
            return OpenCVCamera(settings, state)
        except Exception as exc:
            errors.append(f"opencv: {exc}")

    return PlaceholderCamera(settings, state, "; ".join(errors) or "no camera backend selected")

