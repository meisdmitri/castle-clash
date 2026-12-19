"""Screenshot capture and game-state detection."""

import time

import cv2
import numpy as np

from . import config
from .adb import AndroidDevice


def _load_template(image_path, crop):
    """Load a grayscale reference image and return its selected crop."""
    image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise FileNotFoundError(f"Reference image not found: {image_path}")

    x1, y1, x2, y2 = crop
    template = image[y1:y2, x1:x2]

    if template.size == 0:
        raise ValueError(f"Invalid template crop for {image_path}")

    return image, template


def _match_score(screen, template, region) -> float:
    """Find the best template match score inside a screenshot region."""
    x1, y1, x2, y2 = region
    area = screen[y1:y2, x1:x2]

    if area.shape[0] < template.shape[0] or area.shape[1] < template.shape[1]:
        raise ValueError("Search region is smaller than its template")

    result = cv2.matchTemplate(area, template, cv2.TM_CCOEFF_NORMED)
    return float(cv2.minMaxLoc(result)[1])


def _capture_screen(device: AndroidDevice) -> np.ndarray:
    """Capture the current Android screen as an OpenCV grayscale image."""
    image = device.screenshot()
    return np.asarray(image.convert("L"), dtype=np.uint8)


def wait_until_game_loaded(device: AndroidDevice) -> None:
    """Wait for the loading logo to disappear without a connection-error popup."""
    loading_image, loading_template = _load_template(
        config.LOADING_IMAGE,
        config.LOADING_TEMPLATE_CROP,
    )
    error_image, error_template = _load_template(
        config.ERROR_IMAGE,
        config.ERROR_TEMPLATE_CROP,
    )

    expected_width, expected_height = config.EXPECTED_SCREEN_SIZE
    expected_shape = (expected_height, expected_width)

    if loading_image.shape != expected_shape or error_image.shape != expected_shape:
        raise ValueError(
            "Reference images must be "
            f"{expected_width}x{expected_height}"
        )

    print("[GAME] Waiting for the loading screen...")

    loading_seen = False
    ready_checks = 0
    started_at = time.monotonic()

    while True:
        if time.monotonic() - started_at > config.LOAD_TIMEOUT:
            raise TimeoutError("Game did not finish loading before the timeout")

        screen = _capture_screen(device)

        if screen.shape != expected_shape:
            raise RuntimeError(
                f"Unexpected screenshot size: {screen.shape[1]}x{screen.shape[0]}; "
                f"expected {expected_width}x{expected_height}"
            )

        loading_score = _match_score(
            screen,
            loading_template,
            config.LOADING_SEARCH_REGION,
        )
        error_score = _match_score(
            screen,
            error_template,
            config.ERROR_SEARCH_REGION,
        )

        is_loading = loading_score >= config.MATCH_THRESHOLD
        has_connection_error = error_score >= config.MATCH_THRESHOLD

        if not loading_seen:
            if is_loading:
                loading_seen = True
                print("[GAME] Loading screen detected")
        elif is_loading or has_connection_error:
            ready_checks = 0
        else:
            ready_checks += 1
            if ready_checks >= config.READY_CHECKS:
                print("Игра загружена")
                return

        time.sleep(config.CHECK_INTERVAL)


def wait_for_exit_dialog_and_close(device: AndroidDevice) -> None:
    """Press BACK every two seconds until the exit dialog appears, then close it."""
    exit_image, exit_template = _load_template(
        config.EXIT_IMAGE,
        config.EXIT_TEMPLATE_CROP,
    )

    expected_width, expected_height = config.EXPECTED_SCREEN_SIZE
    expected_shape = (expected_height, expected_width)

    if exit_image.shape != expected_shape:
        raise ValueError(
            "Exit reference image must be "
            f"{expected_width}x{expected_height}"
        )

    print("[GAME] Waiting for the exit confirmation dialog...")

    started_at = time.monotonic()
    next_back_at = started_at

    while True:
        if time.monotonic() - started_at > config.EXIT_DIALOG_TIMEOUT:
            raise TimeoutError(
                "Exit confirmation dialog did not appear before the timeout"
            )

        wait_time = next_back_at - time.monotonic()
        if wait_time > 0:
            time.sleep(wait_time)

        pressed_at = time.monotonic()
        device.press_back()
        next_back_at = pressed_at + config.EXIT_BACK_INTERVAL

        time.sleep(config.EXIT_SCREEN_SETTLE_DELAY)
        screen = _capture_screen(device)

        if screen.shape != expected_shape:
            raise RuntimeError(
                f"Unexpected screenshot size: {screen.shape[1]}x{screen.shape[0]}; "
                f"expected {expected_width}x{expected_height}"
            )

        score = _match_score(
            screen,
            exit_template,
            config.EXIT_SEARCH_REGION,
        )

        if score >= config.EXIT_MATCH_THRESHOLD:
            print(f"[GAME] Exit confirmation dialog detected (score={score:.3f})")
            device.press_back()
            print("[GAME] Exit confirmation dialog closed")
            return
