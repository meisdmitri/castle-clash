# Castle Clash automation

Python automation for launching Castle Clash in MuMuPlayer Pro on macOS.

## Requirements

- macOS with MuMuPlayer Pro installed
- Python 3.10+
- Android SDK Platform Tools (adb) available in PATH
- MuMuPlayer command-line tool (mumutool)

ADB operations are performed through the project-owned wrapper in castle_clash/adb/, backed by adbutils. The wrapper talks to the local ADB Server over its socket API. The ADB CLI is not launched for every operation; it is only needed by adbutils if the ADB Server is not already running and must be started.

## Setup

~~~bash
git clone https://github.com/meisdmitri/castle-clash.git
cd castle-clash

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
~~~

## Configuration

The script has working defaults for the current Mac/MuMu setup. You can override them with environment variables:

| Variable | Default | Description |
| --- | --- | --- |
| MUMUTOOL_PATH | /tmp/com.netease.mumu.nemux-global/mumutool | Path to MuMu's command-line tool |
| ADB_PATH | optional | Explicit ADB executable path, used only if adbutils needs to start ADB Server |
| ADB_SERVER_HOST | 127.0.0.1 | Local ADB Server host |
| ADB_SERVER_PORT | 5037 | Local ADB Server port |
| MUMU_INSTANCE | 1 | MuMu instance index |
| MUMU_HOST_IP | 192.168.1.101 | Mac IP address used to reach the MuMu ADB endpoint |
| SOCKS5_PORT | 1080 | Local SOCKS5 port forwarded into Android |

For example:

~~~bash
export MUMU_INSTANCE=1
export MUMU_HOST_IP="$(ipconfig getifaddr en0)"
~~~

## Run

~~~bash
source .venv/bin/activate
python reconstruction.py
~~~

The script:

1. Starts the selected MuMu instance.
2. Connects to its ADB endpoint through the local ADB Server.
3. Forwards the local SOCKS5 port into Android with adb reverse.
4. Launches Castle Clash.
5. Captures screenshots through adbutils and waits for the loading screen to appear, then waits until neither the loading logo nor the connection-error message is detected.
6. Presses Android BACK every two seconds until the exit confirmation dialog is detected using the header and close-icon area of castle_clash/assets/exit.png.
7. Presses BACK once more to close the detected dialog. The dialog search stops with a timeout after 10 minutes if it never appears.
8. Taps (900, 485), (50, 430), (280, 300), (560, 500), and (800, 480) in sequence. After five seconds it taps (730, 300), waits two seconds and taps (590, 350), then waits another two seconds and taps (590, 350) four times with 0.25-second gaps.

## Project structure

~~~text
castle-clash/
├── castle_clash/
│   ├── adb/
│   │   ├── client.py
│   │   ├── device.py
│   │   └── exceptions.py
│   ├── actions.py
│   ├── assets/
│   ├── app.py
│   ├── config.py
│   ├── emulator.py
│   └── vision.py
├── reconstruction.py
├── requirements.txt
├── .gitignore
└── README.md
~~~

- adb/ exposes the project's stable Android API. adbutils is an implementation detail.
- emulator.py manages MuMu instances.
- vision.py handles screenshots, loading-state detection, and the exit confirmation dialog.
- actions.py contains coordinate-based game interactions.
- app.py orchestrates the startup and interaction sequence.
- config.py contains settings.

New game automation should use AndroidDevice rather than calling adbutils directly. This keeps the rest of the project independent of the selected ADB library.
