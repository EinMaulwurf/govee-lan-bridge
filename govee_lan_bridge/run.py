"""Pass Home Assistant app options to the standalone bridge."""

import json
import os
import sys
import urllib.request


def supervisor_mqtt():
    request = urllib.request.Request(
        "http://supervisor/services/mqtt",
        headers={"Authorization": f"Bearer {os.environ['SUPERVISOR_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        broker = json.load(response)["data"]
    if broker.get("ssl"):
        sys.exit("The bridge requires a plain MQTT listener. Set mqtt_host and mqtt_port in Configuration.")
    return broker


def main():
    with open("/data/options.json", encoding="utf-8") as file:
        options = json.load(file)
    if options["mqtt_host"]:
        broker = {
            "host": options["mqtt_host"],
            "port": options["mqtt_port"],
            "username": options.get("mqtt_username"),
            "password": options.get("mqtt_password"),
        }
    else:
        try:
            broker = supervisor_mqtt()
        except (OSError, KeyError, ValueError):
            sys.exit("MQTT service unavailable. Start the Mosquitto broker app or set mqtt_host in Configuration.")

    os.environ.update({
        "MQTT_HOST": broker["host"],
        "MQTT_PORT": str(broker["port"]),
        "MQTT_USER": broker.get("username") or "",
        "MQTT_PASS": broker.get("password") or "",
        "LAN_DISCOVERY": "1" if options.get("lan_discovery", True) else "0",
        "GOVEE2MQTT_URL": options["govee2mqtt_url"],
    })
    os.execv(sys.executable, [sys.executable, "-u", "/app/bridge.py"])


if __name__ == "__main__":
    main()
