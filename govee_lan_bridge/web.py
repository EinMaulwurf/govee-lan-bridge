"""Read-only device inventory served through Home Assistant ingress."""

from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
import threading
from urllib.parse import urlsplit


PAGE = Template(Path(__file__).with_name("devices.html").read_text(encoding="utf-8"))
ROW = Template("""<tr>
  <th scope="row">$name</th>
  <td>$model</td>
  <td class="address">$address</td>
  <td class="$style">$status</td>
</tr>""")
SUPERVISOR_IP = "172.30.32.2"


def render_devices(bridge):
    entries = bridge.inventory_snapshot()
    rows = []
    for entry in entries:
        name = entry.get("name") or entry.get("key") or entry.get("sku") or "Unnamed light"
        if not bridge.inventory.profile(entry):
            status, style = "Unsupported model", "muted"
        elif not entry.get("enabled", True):
            status, style = "Disabled", "muted"
        elif not entry.get("ip"):
            status, style = "Waiting for IP", "muted"
        else:
            status, style = "Enabled", "enabled"
        rows.append(ROW.substitute(name=escape(name), model=escape(entry.get("sku") or "—"),
                                   address=escape(entry.get("ip") or "—"), status=status, style=style))
    if not rows:
        rows.append('<tr><td class="empty" colspan="4">No lights found yet.</td></tr>')
    count = len(entries)
    return PAGE.substitute(source=escape(bridge.inventory.discovery_source),
                           count=f"{count} {'light' if count == 1 else 'lights'}", rows="\n".join(rows))


class InventoryHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if urlsplit(self.path).path != "/":
            self.send_error(404)
            return
        body = render_devices(self.server.bridge).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


class IngressServer(ThreadingHTTPServer):
    def __init__(self, address, bridge):
        self.bridge = bridge
        super().__init__(address, InventoryHandler)

    def verify_request(self, request, client_address):
        return client_address[0] == SUPERVISOR_IP


def start_web_ui(bridge, host, port):
    server = IngressServer((host, port), bridge)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
