"""MuMuPlayer and ADB operations."""

import json
import subprocess
import time

from . import config


def _get_adb_port() -> int:
    """Read the ADB port assigned to the selected MuMu instance."""
    output = subprocess.check_output(
        [config.MUMUTOOL, "info", config.INSTANCE],
        text=True,
    )
    info = json.loads(output)

    if info.get("errcode") != 0:
        raise RuntimeError(f"mumutool info failed: {info.get('message', '')}")

    return int(info["return"]["adb_port"])


def start_instance() -> None:
    """Start the configured MuMu instance."""
    subprocess.run(
        [config.MUMUTOOL, "open", config.INSTANCE],
        check=True,
        capture_output=True,
        text=True,
    )


def connect_adb() -> str:
    """Wait for the MuMu ADB endpoint and return its device selector."""
    last_error = "ADB endpoint did not become ready"

    for attempt in range(1, config.ADB_RETRIES + 1):
        time.sleep(config.ADB_RETRY_DELAY)

        port = _get_adb_port()
        device = f"{config.HOST_IP}:{port}"

        connect_result = subprocess.run(
            [config.ADB, "connect", device],
            capture_output=True,
            text=True,
        )

        state_result = subprocess.run(
            [config.ADB, "-s", device, "get-state"],
            capture_output=True,
            text=True,
        )

        if state_result.returncode == 0 and state_result.stdout.strip() == "device":
            print(f"[ADB] Connected: {device}")
            return device

        last_error = (
            connect_result.stderr.strip()
            or connect_result.stdout.strip()
            or state_result.stderr.strip()
            or state_result.stdout.strip()
            or last_error
        )
        print(f"[ADB] Waiting ({attempt}/{config.ADB_RETRIES}): {last_error}")

    raise TimeoutError(f"Could not connect to MuMu over ADB: {last_error}")


def forward_socks5(device: str) -> None:
    """Forward the Mac's local SOCKS5 port into the Android instance."""
    port = str(config.SOCKS5_PORT)
    subprocess.run(
        [
            config.ADB,
            "-s",
            device,
            "reverse",
            f"tcp:{port}",
            f"tcp:{port}",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    print(f"[ADB] Reverse tcp:{port} configured")


def launch_game(device: str) -> None:
    """Launch Castle Clash using its Android activity."""
    result = subprocess.run(
        [
            config.ADB,
            "-s",
            device,
            "shell",
            "am",
            "start",
            "-n",
            config.GAME_COMPONENT,
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    message = result.stdout.strip()
    if message:
        print(f"[GAME] {message}")
