"""MuMuPlayer instance management."""

import json
import subprocess
import time

from . import config
from .adb import AdbClient, AdbConnectionError, AndroidDevice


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


def connect_adb() -> AndroidDevice:
    """Wait for the MuMu ADB endpoint and return an AndroidDevice."""
    adb = AdbClient()
    last_error = "ADB endpoint did not become ready"

    for attempt in range(1, config.ADB_RETRIES + 1):
        port = _get_adb_port()
        serial = f"{config.HOST_IP}:{port}"

        try:
            device = adb.connect(serial)
            print(f"[ADB] Connected: {serial}")
            return device
        except AdbConnectionError as exc:
            last_error = str(exc)
            print(f"[ADB] Waiting ({attempt}/{config.ADB_RETRIES}): {last_error}")

            if attempt < config.ADB_RETRIES:
                time.sleep(config.ADB_RETRY_DELAY)

    raise TimeoutError(f"Could not connect to MuMu over ADB: {last_error}")


def forward_socks5(device: AndroidDevice) -> None:
    """Forward the Mac's local SOCKS5 port into the Android instance."""
    device.reverse_port(config.SOCKS5_PORT)
    print(f"[ADB] Reverse tcp:{config.SOCKS5_PORT} configured")


def launch_game(device: AndroidDevice) -> None:
    """Launch Castle Clash using its Android activity."""
    output = device.launch_activity(config.GAME_COMPONENT)
    if output:
        print(f"[GAME] {output}")
