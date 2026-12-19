"""Project settings and image-detection parameters."""

import os
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = PACKAGE_DIR.parent
ASSETS_DIR = PACKAGE_DIR / "assets"

# MuMuPlayer command-line tool
MUMUTOOL = os.getenv(
    "MUMUTOOL_PATH",
    "/tmp/com.netease.mumu.nemux-global/mumutool",
)
INSTANCE = os.getenv("MUMU_INSTANCE", "1")
HOST_IP = os.getenv("MUMU_HOST_IP", "192.168.1.101")

# Local ADB Server
ADB_SERVER_HOST = os.getenv("ADB_SERVER_HOST", "127.0.0.1")
ADB_SERVER_PORT = int(os.getenv("ADB_SERVER_PORT", "5037"))
ADB_EXECUTABLE = os.getenv("ADB_PATH")  # Used only if adbutils must start the server.
ADB_SOCKET_TIMEOUT = 10.0
ADB_CONNECT_TIMEOUT = 5.0
ADB_DEVICE_TIMEOUT = 5.0
ADB_COMMAND_TIMEOUT = 15.0
ADB_SCREENSHOT_TIMEOUT = 20.0

ADB_RETRIES = 10
ADB_RETRY_DELAY = 5.0

# SOCKS5 reverse mapping
SOCKS5_PORT = int(os.getenv("SOCKS5_PORT", "1080"))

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

# Exit confirmation dialog detection and handling
EXIT_IMAGE = ASSETS_DIR / "exit.png"
EXIT_TEMPLATE_CROP = (360, 112, 710, 154)
EXIT_SEARCH_REGION = (300, 80, 760, 190)
EXIT_MATCH_THRESHOLD = 0.82
EXIT_BACK_INTERVAL = 2.0
EXIT_SCREEN_SETTLE_DELAY = 0.5
EXIT_DIALOG_TIMEOUT = 600
