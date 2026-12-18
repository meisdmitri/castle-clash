import json
import subprocess
import time
from pathlib import Path

import cv2
import numpy as np

MUMUTOOL = "/tmp/com.netease.mumu.nemux-global/mumutool"
ADB = "adb"
INSTANCE = "1"
HOST_IP = "192.168.1.101"

RETRIES = 10
RETRY_DELAY = 5.0

# Game loading detection
CHECK_INTERVAL = 1.0
LOAD_TIMEOUT = 600
MATCH_THRESHOLD = 0.82
READY_CHECKS = 3

BASE_DIR = Path(__file__).resolve().parent


def match_score(screen, template, region):
    x1, y1, x2, y2 = region
    area = screen[y1:y2, x1:x2]
    result = cv2.matchTemplate(area, template, cv2.TM_CCOEFF_NORMED)
    return cv2.minMaxLoc(result)[1]


# Load reference screenshots
loading_image = cv2.imread(
    str(BASE_DIR / "loading_screen.png"), cv2.IMREAD_GRAYSCALE
)
error_image = cv2.imread(
    str(BASE_DIR / "bad_connection.png"), cv2.IMREAD_GRAYSCALE
)

if loading_image is None or error_image is None:
    raise FileNotFoundError("Не найдены loading_screen.png или bad_connection.png")

# Stable parts of the screens: the Castle Clash logo and the connection-error text.
loading_template = loading_image[350:480, 350:620]
error_template = error_image[238:278, 295:665]

subprocess.run([MUMUTOOL, "open", INSTANCE], check=True, capture_output=True)

for attempt in range(1, RETRIES + 1):
    time.sleep(RETRY_DELAY)
    info = json.loads(
        subprocess.check_output([MUMUTOOL, "info", INSTANCE], text=True)
    )
    port = info["return"]["adb_port"]
    device = f"{HOST_IP}:{port}"
    output = subprocess.check_output([ADB, "connect", device], text=True).strip()

    if "connected to" in output or "already connected to" in output:
        print("[ADB]: " + output)
        break

    print(f"[ADB] ({attempt}/{RETRIES}) {output}")
else:
    raise RuntimeError("ADB не подключился")

info = json.loads(
    subprocess.check_output([MUMUTOOL, "info", INSTANCE], text=True)
)
port = info["return"]["adb_port"]
device = f"{HOST_IP}:{port}"

subprocess.run(
    [ADB, "-s", device, "reverse", "tcp:1080", "tcp:1080"],
    check=True,
)

subprocess.run(
    [
        ADB,
        "-s",
        device,
        "shell",
        "am",
        "start",
        "-n",
        "com.igg.castleclash/.CastleClash",
    ],
    check=True,
)

print("[GAME] Жду появления экрана загрузки...")

loading_seen = False
ready_frames = 0
start_time = time.monotonic()

while True:
    if time.monotonic() - start_time > LOAD_TIMEOUT:
        raise TimeoutError("Игра не загрузилась за отведённое время")

    raw = subprocess.check_output(
        [ADB, "-s", device, "exec-out", "screencap", "-p"]
    )
    screen = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_GRAYSCALE)

    if screen is None:
        time.sleep(CHECK_INTERVAL)
        continue

    if screen.shape != loading_image.shape:
        raise RuntimeError(
            f"Разрешение экрана {screen.shape[1]}x{screen.shape[0]} "
            f"не совпадает с эталоном "
            f"{loading_image.shape[1]}x{loading_image.shape[0]}"
        )

    loading_score = match_score(
        screen, loading_template, (330, 330, 640, 500)
    )
    error_score = match_score(
        screen, error_template, (275, 220, 685, 295)
    )

    is_loading = loading_score >= MATCH_THRESHOLD
    has_error = error_score >= MATCH_THRESHOLD

    if not loading_seen:
        if is_loading:
            loading_seen = True
            print("[GAME] Экран загрузки обнаружен")
    elif is_loading or has_error:
        ready_frames = 0
    else:
        ready_frames += 1
        if ready_frames >= READY_CHECKS:
            print("Игра загружена")
            break

    time.sleep(CHECK_INTERVAL)


# subprocess.run([ADB, "disconnect", device], check=True)
