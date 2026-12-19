"""Application orchestration."""

from .actions import run_initial_actions
from .emulator import connect_adb, forward_socks5, launch_game, start_instance
from .vision import wait_for_exit_dialog_and_close, wait_until_game_loaded


def main() -> None:
    """Run the full MuMuPlayer -> ADB -> Castle Clash startup flow."""
    print("[MUMU] Starting instance...")
    start_instance()

    device = connect_adb()
    forward_socks5(device)

    launch_game(device)
    wait_until_game_loaded(device)
    wait_for_exit_dialog_and_close(device)
    run_initial_actions(device)
