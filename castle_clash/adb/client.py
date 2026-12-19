"""ADB Server connection and Android device discovery."""

import os

import adbutils

from .. import config
from .device import AndroidDevice
from .exceptions import AdbConnectionError


class AdbClient:
    """Small project-owned wrapper around adbutils.AdbClient."""

    def __init__(self) -> None:
        # adbutils uses this executable only when it needs to start ADB Server.
        if config.ADB_EXECUTABLE:
            os.environ.setdefault("ADBUTILS_ADB_PATH", config.ADB_EXECUTABLE)

        self._client = adbutils.AdbClient(
            host=config.ADB_SERVER_HOST,
            port=config.ADB_SERVER_PORT,
            socket_timeout=config.ADB_SOCKET_TIMEOUT,
        )

    def connect(self, serial: str) -> AndroidDevice:
        """Connect to a device and return the project's device wrapper."""
        try:
            output = self._client.connect(
                serial,
                timeout=config.ADB_CONNECT_TIMEOUT,
            )
            message = output.lower()

            if "unable to connect" in message or "failed to connect" in message:
                raise AdbConnectionError(output)

            self._client.wait_for(
                serial,
                state="device",
                timeout=config.ADB_DEVICE_TIMEOUT,
            )

            return AndroidDevice(self._client.device(serial=serial))

        except AdbConnectionError:
            raise
        except Exception as exc:
            raise AdbConnectionError(
                f"Could not connect to Android device {serial}: {exc}"
            ) from exc
