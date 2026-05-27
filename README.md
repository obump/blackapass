# Blackpass

라즈베리파이에서 카메라 영상을 웹으로 실시간 스트리밍하고, 압력 감지 센서와 RFID 리더 값을 함께 확인하는 Python 서버입니다.

기존 Android 앱은 WebView 방식으로 라즈베리파이 웹 주소를 띄우는 구조였기 때문에, 이 서버를 실행한 뒤 Android WebView 주소를 `http://<라즈베리파이IP>:5000`으로 연결하면 됩니다.

## 주요 기능

- 라즈베리파이 카메라 실시간 MJPEG 스트리밍
- Android WebView 또는 모바일 브라우저용 웹 화면
- 압력 감지 센서를 통한 충돌 감지
- MFRC522 RFID 리더를 통한 UID 추출
- UID별 사용자 정보 표시
- 최근 충돌/RFID 이벤트 기록
- `/api/status`, `/api/events` JSON API 제공

## 프로젝트 구조

```text
blackpass/
  camera.py      # 카메라 스트리밍 처리
  pressure.py    # 압력 센서 GPIO 감지
  rfid.py        # RFID UID 읽기
  server.py      # Flask 라우터와 API
  state.py       # 현재 상태와 이벤트 기록
  users.py       # UID 사용자 정보 로드
templates/
  index.html     # WebView에서 띄울 화면
static/
  app.js         # 상태 polling
  styles.css     # 화면 스타일
data/
  users.example.json
```

## 하드웨어

- Raspberry Pi
- Raspberry Pi Camera Module, 5MP 카메라 모듈 기준
- MFRC522 RFID 모듈
- 압력 감지 센서

기본 GPIO 설정은 `.env.example`에 있습니다.

## 설치

라즈베리파이에서 실행합니다.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

카메라 라이브러리가 없다면 설치합니다.

```bash
sudo apt update
sudo apt install -y python3-picamera2
```

RFID 모듈을 쓰려면 SPI가 켜져 있어야 합니다.

```bash
sudo raspi-config
```

`Interface Options`에서 SPI와 Camera를 활성화합니다.

## 설정

```bash
cp .env.example .env
cp data/users.example.json data/users.json
```

`.env`에서 배선에 맞게 값을 수정합니다.

```text
APP_HOST=0.0.0.0
APP_PORT=5000

CAMERA_BACKEND=auto
CAMERA_WIDTH=640
CAMERA_HEIGHT=480
CAMERA_FPS=20

PRESSURE_ENABLED=true
PRESSURE_GPIO_PIN=17
PRESSURE_ACTIVE_LOW=false

RFID_ENABLED=true
RFID_USERS_FILE=data/users.json
```

`PRESSURE_GPIO_PIN`은 BCM GPIO 번호입니다. 센서가 충돌 시 LOW를 출력하면 `PRESSURE_ACTIVE_LOW=true`로 바꿉니다.

## RFID 사용자 정보

`data/users.json`에 UID별 사용자 정보를 넣으면 카드 태그 시 화면에 표시됩니다.

```json
{
  "1234567890": {
    "name": "Hong Gil Dong",
    "role": "admin",
    "plate": "12A3456"
  }
}
```

## 실행

```bash
python app.py
```

브라우저 또는 Android WebView에서 접속합니다.

```text
http://<라즈베리파이IP>:5000
```

영상 스트림 주소:

```text
http://<라즈베리파이IP>:5000/video_feed
```

상태 API:

```text
http://<라즈베리파이IP>:5000/api/status
```

이벤트 API:

```text
http://<라즈베리파이IP>:5000/api/events
```

## Android WebView 연결

Android 앱에서 WebView를 사용한다면 다음 주소를 로드하면 됩니다.

```text
http://<라즈베리파이IP>:5000
```

예전처럼 하단 네비게이션의 비디오 탭에서 이 주소를 열면, 1차 화면으로 실시간 영상이 표시되고 아래에 충돌 감지/RFID UID/최근 기록이 표시됩니다.

## motion 방식과 차이

예전 프로젝트는 `motion` 서비스를 사용해 `http://<라즈베리파이IP>:8081` 같은 주소로 카메라 영상을 띄운 구조였습니다.

이 프로젝트는 Python Flask 서버가 직접 `/video_feed`로 MJPEG 스트림을 내보내므로 `motion` 설치가 필수는 아닙니다.

기존 `motion` 방식을 계속 쓰고 싶다면 라즈베리파이에서 다음처럼 설정할 수 있습니다.

```bash
sudo apt install -y motion
sudo nano /etc/motion/motion.conf
sudo systemctl enable motion
sudo systemctl start motion
```

주요 설정값:

```text
daemon on
stream_localhost off
webcontrol_localhost off
framerate 20
```

## systemd 서비스 등록

라즈베리파이 부팅 시 자동 실행하려면 `deploy/blackpass.service`를 수정한 뒤 등록합니다.

```bash
sudo cp deploy/blackpass.service /etc/systemd/system/blackpass.service
sudo systemctl daemon-reload
sudo systemctl enable --now blackpass
sudo systemctl status blackpass
```

