"""Start the bridge and its web interface in the Home Assistant app."""

import http.client
import json
import os
import socket
import sys
import urllib.request


class SupervisorSocketConnection(http.client.HTTPConnection):
    def __init__(self, socket_path):
        super().__init__("localhost", timeout=10)
        self.socket_path = socket_path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self.socket_path)


def supervisor_get(path):
    if socket_path := os.environ.get("SUPERVISOR_SOCKET"):
        connection = SupervisorSocketConnection(socket_path)
        try:
            connection.request("GET", path)
            with connection.getresponse() as response:
                if response.status != 200:
                    raise OSError(f"Supervisor returned HTTP {response.status} for {path}")
                return json.load(response)["data"]
        except http.client.HTTPException as exc:
            raise OSError(f"Supervisor socket request failed for {path}") from exc
        finally:
            connection.close()

    # Older Supervisor versions only provide the app token.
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

    ingress_address = None
    try:
        # Supervisor creates its socket with root-only permissions.
        info = supervisor_get("/addons/self/info")
        ingress_address = (info["ip_address"], int(info["ingress_port"]))
    except (OSError, KeyError, TypeError, ValueError) as exc:
        log(f"Web UI unavailable: {exc}")

    drop_privileges()
    bridge = Bridge()
    if ingress_address:
        try:
            start_web_ui(bridge, *ingress_address)
        except OSError as exc:
            log(f"Web UI unavailable: {exc}")
    bridge.run()


if __name__ == "__main__":
    main()
