# Castle Clash automation

Python automation for launching Castle Clash in MuMuPlayer Pro on macOS.

## Requirements

- macOS with MuMuPlayer Pro installed
- Python 3.10+
- Android Debug Bridge (adb) available in PATH
- MuMuPlayer command-line tool (mumutool)

## Setup

Clone the repository and create a virtual environment:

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
| ADB_PATH | adb | ADB executable or full path |
| MUMU_INSTANCE | 1 | MuMu instance index |
| MUMU_HOST_IP | 192.168.1.101 | Mac IP address used by the emulator to reach ADB |
| SOCKS5_PORT | 1080 | Local SOCKS5 port forwarded into Android |

For example, set the instance and Mac IP before running:

~~~bash
export MUMU_INSTANCE=1
export MUMU_HOST_IP="$(ipconfig getifaddr en0)"
~~~

If MuMu's command-line tool moves after an update, set MUMUTOOL_PATH to its current location.

## Run

Activate the virtual environment and run:

~~~bash
source .venv/bin/activate
python reconstruction.py
~~~

The script:

1. Starts the selected MuMu instance.
2. Waits for ADB and connects to the instance.
3. Forwards the local SOCKS5 port into Android with adb reverse.
4. Launches Castle Clash.
5. Waits for the loading screen to appear, then waits until neither the loading logo nor the connection-error message is detected.
6. Prints "Игра загружена" after three consecutive ready checks.

## Loading-screen detection

Reference images are stored in castle_clash/assets/.
The current detector compares small, fixed regions of the 960x540 screenshots:

- Castle Clash logo on the loading screen
- Connection-error text

Detection settings and crop coordinates are in castle_clash/config.py. The match threshold may need adjustment if the game artwork or UI changes.

## Project structure

~~~text
castle-clash/
├── castle_clash/
│   ├── assets/
│   │   ├── bad_connection.png
│   │   ├── icon.png
│   │   ├── igg.png
│   │   └── loading_screen.png
│   ├── app.py
│   ├── config.py
│   ├── emulator.py
│   ├── vision.py
│   └── __init__.py
├── reconstruction.py
├── requirements.txt
├── .gitignore
└── README.md
~~~

reconstruction.py is kept as the simple entry point. New features should be added as focused modules inside castle_clash/.
