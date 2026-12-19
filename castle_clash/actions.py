"""Coordinate-based game interaction sequences."""

import time

from .adb import AndroidDevice


INITIAL_TAPS = (
    (900, 485),
    (50, 430),
    (280, 300),
    (560, 500),
    (800, 480),
)
FOLLOW_UP_TAP = (730, 300)
REPEATED_TAP = (590, 350)

INITIAL_WAIT = 5.0
FOLLOW_UP_WAIT = 2.0
REPEATED_TAP_INTERVAL = 0.25
REPEATED_TAP_COUNT = 4


def run_initial_actions(device: AndroidDevice) -> None:
    """Perform the first sequence of taps after the exit dialog is closed."""
    print("[GAME] Running the initial tap sequence...")

    for x, y in INITIAL_TAPS:
        device.tap(x, y)

    time.sleep(INITIAL_WAIT)
    device.tap(*FOLLOW_UP_TAP)

    time.sleep(FOLLOW_UP_WAIT)
    device.tap(*REPEATED_TAP)

    time.sleep(FOLLOW_UP_WAIT)
    for index in range(REPEATED_TAP_COUNT):
        device.tap(*REPEATED_TAP)
        if index < REPEATED_TAP_COUNT - 1:
            time.sleep(REPEATED_TAP_INTERVAL)

    print("[GAME] Initial action sequence completed")
