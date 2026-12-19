"""Project settings and image-detection parameters."""

import os
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = PACKAGE_DIR.parent
ASSETS_DIR = PACKAGE_DIR / "assets"

# MuMuPlayer and ADB
MUMUTOOL = os.getenv(
    "MUMUTOOL_PATH",
    "/tmp/com.netease.mumu.nemux-global/mumutool",
)
ADB = os.getenv("ADB_PATH", "adb")
INSTANCE = os.getenv("MUMU_INSTANCE", "1")
HOST_IP = os.getenv("MUMU_HOST_IP", "192.168.1.101")
SOCKS5_PORT = int(os.getenv("SOCKS5_PORT", "1080"))

ADB_RETRIES = 10
ADB_RETRY_DELAY = 5.0

# Castle Clash Android component
GAME_COMPONENT = "com.igg.castleclash/.CastleClash"

# Screenshot and loading detection
EXPECTED_SCREEN_SIZE = (960, 540)  # width, height
CHECK_INTERVAL = 1.0
LOAD_TIMEOUT = 600
MATCH_THRESHOLD = 0.82
READY_CHECKS = 3

LOADING_IMAGE = ASSETS_DIR / "loading_screen.png"
ERROR_IMAGE = ASSETS_DIR / "bad_connection.png"

# Coordinates use (x1, y1, x2, y2) on the 960x540 reference screenshots.
LOADING_TEMPLATE_CROP = (350, 350, 620, 480)
LOADING_SEARCH_REGION = (330, 330, 640, 500)

ERROR_TEMPLATE_CROP = (295, 238, 665, 278)
ERROR_SEARCH_REGION = (275, 220, 685, 295)
