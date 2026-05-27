from __future__ import annotations

import atexit
import time
from collections.abc import Iterator

from flask import Flask, Response, jsonify, render_template

from blackpass.camera import Camera, create_camera
from blackpass.config import Settings
from blackpass.pressure import PressureMonitor
from blackpass.rfid import RFIDReader
from blackpass.state import RuntimeState


def create_app(settings: Settings) -> Flask:
    app = Flask(__name__)
    state = RuntimeState()
    camera = create_camera(settings, state)
    pressure = PressureMonitor(settings, state)
    rfid = RFIDReader(settings, state)

    pressure.start()
    rfid.start()

    def shutdown() -> None:
        pressure.stop()
        rfid.stop()
        camera.close()

    atexit.register(shutdown)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/video_feed")
    def video_feed():
        return Response(
            _mjpeg_frames(camera, settings),
            mimetype="multipart/x-mixed-replace; boundary=frame",
            headers={"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0"},
        )

    @app.get("/api/status")
    def api_status():
        return jsonify(state.snapshot())

    @app.get("/api/rfid/last")
    def api_rfid_last():
        snapshot = state.snapshot()["rfid"]
        return jsonify(snapshot)

    @app.get("/api/events")
    def api_events():
        return jsonify(state.snapshot()["events"])

    return app


def _mjpeg_frames(camera: Camera, settings: Settings) -> Iterator[bytes]:
    delay = 1 / max(settings.camera_fps, 1)
    while True:
        try:
            frame = camera.get_jpeg()
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n"
                b"Content-Length: " + str(len(frame)).encode("ascii") + b"\r\n\r\n" + frame + b"\r\n"
            )
            time.sleep(delay)
        except GeneratorExit:
            break
        except Exception:
            time.sleep(0.2)
