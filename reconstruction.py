import json
import subprocess
import time

MUMUTOOL = "/tmp/com.netease.mumu.nemux-global/mumutool"
ADB = "adb"
INSTANCE = "1"
HOST_IP = "192.168.1.101"

RETRIES = 10
RETRY_DELAY = 5.0

subprocess.run([MUMUTOOL, "open", INSTANCE], check=True, capture_output=True)

for attempt in range(1, RETRIES + 1):
    time.sleep(RETRY_DELAY)
    info = json.loads(subprocess.check_output([MUMUTOOL, "info", INSTANCE], text=True))
    port = info["return"]["adb_port"]
    device = f"{HOST_IP}:{port}"
    output = subprocess.check_output([ADB, "connect", device], text=True).strip()
    if "connected to" in output:
        print("[ADB]: " + output)
        break
    print(f"[ADB] ({attempt}/{RETRIES}) {output}")
else:
    raise RuntimeError("not connected")

info = json.loads(subprocess.check_output([MUMUTOOL, "info", INSTANCE], text=True))
port = info["return"]["adb_port"]
device = f"{HOST_IP}:{port}"

subprocess.run([ADB, "-s", device, "reverse", "tcp:1080", "tcp:1080"], check=True)

subprocess.run(
    [
        ADB,
        "-s",
        device,
        "shell",
        "am",
        "start",
        "-n",
        "com.igg.castleclash/.CastleClash",
    ],
    check=True,
)



# subprocess.run([ADB, "disconnect", device], check=True)
