"""High-level Android device operations used by this project."""

from __future__ import annotations

from .. import config
from . import exceptions


class AndroidDevice:
    """Stable project API around an adbutils device object."""

    def __init__(self, device) -> None:
        self._device = device
        self.serial = device.serial

    def shell(self, command: str | list[str], timeout: float | None = None) -> str:
        """Run an Android shell command and return its text output."""
        try:
            return self._device.shell(
                command,
                timeout=timeout or config.ADB_COMMAND_TIMEOUT,
            )
        except Exception as exc:
            raise exceptions.AdbCommandError(
                f"Shell command failed on {self.serial}: {exc}"
            ) from exc

    def screencap(self) -> bytes:
        """Capture the Android screen and return PNG bytes."""
        try:
            data = self._device.shell(
                "screencap -p",
                encoding=None,
                timeout=config.ADB_SCREENSHOT_TIMEOUT,
            )
        except Exception as exc:
            raise exceptions.AdbCommandError(
                f"Could not capture screen on {self.serial}: {exc}"
            ) from exc

        if not isinstance(data, bytes) or not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise exceptions.AdbCommandError(
                f"Device {self.serial} returned invalid PNG screenshot data"
            )

        return data

    def reverse_port(self, port: int) -> None:
        """Forward a device-local TCP port back to the same host TCP port."""
        if not 1 <= int(port) <= 65535:
            raise ValueError(f"Invalid TCP port: {port}")

        address = f"tcp:{int(port)}"
        try:
            self._device.reverse(address, address)
        except Exception as exc:
            raise exceptions.AdbCommandError(
                f"Could not reverse {address} on {self.serial}: {exc}"
            ) from exc

    def launch_activity(self, component: str) -> str:
        """Launch an Android activity and check its exit status."""
        try:
            result = self._device.shell2(
                f"am start -n {component}",
                timeout=config.ADB_COMMAND_TIMEOUT,
            )
        except Exception as exc:
            raise exceptions.AdbCommandError(
                f"Could not launch {component} on {self.serial}: {exc}"
            ) from exc

        if result.returncode != 0:
            raise exceptions.AdbCommandError(
                result.output.strip() or f"Android failed to launch {component}"
            )

        return result.output.strip()

    def tap(self, x: int, y: int) -> None:
        """Tap a screen coordinate."""
        try:
            self._device.click(int(x), int(y))
        except Exception as exc:
            raise exceptions.AdbCommandError(
                f"Tap failed on {self.serial}: {exc}"
            ) from exc

    def swipe(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        duration: float = 0.5,
    ) -> None:
        """Swipe between screen coordinates; duration is in seconds."""
        try:
            self._device.swipe(x1, y1, x2, y2, duration)
        except Exception as exc:
            raise exceptions.AdbCommandError(
                f"Swipe failed on {self.serial}: {exc}"
            ) from exc
