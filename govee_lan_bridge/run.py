"""Start the bridge and its web interface in the Home Assistant app."""

import json
import os
import sys
import urllib.request


def supervisor_get(path):
    request = urllib.request.Request(
        f"http://supervisor{path}",
        headers={"Authorization": f"Bearer {os.environ['SUPERVISOR_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.load(response)["data"]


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
            broker = supervisor_get("/services/mqtt")
        except (OSError, KeyError, ValueError):
            sys.exit("MQTT service unavailable. Start the Mosquitto broker app or set mqtt_host in Configuration.")
        if broker.get("ssl"):
            sys.exit("The bridge requires a plain MQTT listener. Set mqtt_host and mqtt_port in Configuration.")

    os.environ.update({
        "MQTT_HOST": broker["host"],
        "MQTT_PORT": str(broker["port"]),
        "MQTT_USER": broker.get("username") or "",
        "MQTT_PASS": broker.get("password") or "",
        "LAN_DISCOVERY": "1" if options.get("lan_discovery", True) else "0",
        "GOVEE2MQTT_URL": options["govee2mqtt_url"],
    })
    # The bridge reads its settings during import.
    from bridge import Bridge, drop_privileges, log
    from web import start_web_ui

    drop_privileges()
    bridge = Bridge()
    try:
        info = supervisor_get("/addons/self/info")
        start_web_ui(bridge, info["ip_address"], int(info["ingress_port"]))
    except (OSError, KeyError, TypeError, ValueError) as exc:
        log(f"Web UI unavailable: {exc}")
    bridge.run()


if __name__ == "__main__":
    main()
