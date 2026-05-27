# Blackpass Raspberry Pi Server

Raspberry Pi camera video streaming server with pressure collision detection and RFID UID reading.

## Features

- Live camera stream over HTTP as MJPEG
- Web dashboard for Android WebView or browser
- Pressure sensor collision state via GPIO input
- RFID UID reading with MFRC522
- JSON status API
- Hardware modules fail gracefully when running on a non-Raspberry Pi machine

## Hardware Assumptions

- Raspberry Pi OS with camera enabled
- Raspberry Pi Camera Module using `picamera2`
- MFRC522 RFID reader connected over SPI
- Pressure/collision sensor connected as a digital GPIO input

Default GPIO settings are in `.env.example`.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Raspberry Pi OS, install camera support if it is not already present:

```bash
sudo apt update
sudo apt install -y python3-picamera2
```

MFRC522 and GPIO libraries usually require SPI and GPIO access:

```bash
sudo raspi-config
```

Enable:

- Interface Options > SPI
- Interface Options > Camera, if available on your OS image

## Configure

```bash
cp .env.example .env
cp data/users.example.json data/users.json
```

Edit `.env` for your wiring.

Important settings:

- `PRESSURE_GPIO_PIN`: BCM pin number for the pressure sensor
- `PRESSURE_ACTIVE_LOW`: set `true` when the sensor pulls the pin low on collision
- `RFID_ENABLED`: set `false` if no RFID reader is connected
- `CAMERA_BACKEND`: `picamera2`, `opencv`, or `auto`
- `RFID_USERS_FILE`: JSON file that maps RFID UID values to user info

Example `data/users.json`:

```json
{
  "1234567890": {
    "name": "홍길동",
    "role": "관리자",
    "plate": "12가3456"
  }
}
```

## Run

```bash
python app.py
```

Open:

```text
http://<raspberry-pi-ip>:5000
```

MJPEG stream:

```text
http://<raspberry-pi-ip>:5000/video_feed
```

Status API:

```text
http://<raspberry-pi-ip>:5000/api/status
```

Event API:

```text
http://<raspberry-pi-ip>:5000/api/events
```

## Motion Alternative

Your old version used the `motion` service. This project does not require it, because Python streams the camera directly through `/video_feed`.

If you want to keep the old motion setup instead, install and configure it on the Pi:

```bash
sudo apt install -y motion
sudo nano /etc/motion/motion.conf
sudo systemctl enable motion
sudo systemctl start motion
```

Common `motion.conf` values:

```text
daemon on
stream_localhost off
webcontrol_localhost off
framerate 20
```

Then point the Android WebView or browser to the Pi IP and motion port, often:

```text
http://<raspberry-pi-ip>:8081
```

## Android App

If your Android app is just a WebView wrapper, point it to:

```text
http://<raspberry-pi-ip>:5000
```

For API use, poll `/api/status` every 300-1000 ms and display `/video_feed` as an image stream.

## Optional systemd Service

Copy `deploy/blackpass.service` to `/etc/systemd/system/blackpass.service`, then edit paths and user if needed.

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now blackpass
sudo systemctl status blackpass
```
