const cameraState = document.querySelector("#cameraState");
const collisionValue = document.querySelector("#collisionValue");
const pressureDetail = document.querySelector("#pressureDetail");
const uidValue = document.querySelector("#uidValue");
const uidDetail = document.querySelector("#uidDetail");
const serverTime = document.querySelector("#serverTime");
const userValue = document.querySelector("#userValue");
const userDetail = document.querySelector("#userDetail");
const eventList = document.querySelector("#eventList");

const formatDate = (value) => {
  if (!value) return "-";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString();
};

async function refreshStatus() {
  try {
    const response = await fetch("/api/status", { cache: "no-store" });
    const status = await response.json();

    cameraState.textContent = status.camera.ok ? "CAMERA ON" : "CAMERA OFF";
    cameraState.dataset.ok = String(status.camera.ok);

    collisionValue.textContent = status.pressure.collision ? "감지됨" : "정상";
    collisionValue.dataset.alert = String(status.pressure.collision);
    pressureDetail.textContent = status.pressure.ok
      ? `변경: ${formatDate(status.pressure.changed_at)}`
      : status.pressure.error || "센서 비활성";

    uidValue.textContent = status.rfid.last_uid || "-";
    uidDetail.textContent = status.rfid.ok
      ? `인식: ${formatDate(status.rfid.last_uid_at)}`
      : status.rfid.error || "RFID 비활성";

    const user = status.rfid.last_user;
    userValue.textContent = user?.name || "-";
    userDetail.textContent = user
      ? [user.role, user.plate].filter(Boolean).join(" / ") || "등록 사용자"
      : status.rfid.last_uid
        ? "등록되지 않은 UID"
        : "카드 대기 중";

    eventList.replaceChildren(
      ...(status.events || []).slice(0, 8).map((event) => {
        const item = document.createElement("li");
        const title = document.createElement("span");
        const time = document.createElement("small");
        title.textContent = event.message;
        time.textContent = formatDate(event.created_at);
        item.append(title, time);
        return item;
      })
    );

    serverTime.textContent = `서버 시간 ${formatDate(status.server_time)}`;
  } catch (error) {
    cameraState.textContent = "OFFLINE";
    cameraState.dataset.ok = "false";
    serverTime.textContent = "서버 연결 실패";
  }
}

refreshStatus();
setInterval(refreshStatus, 500);
