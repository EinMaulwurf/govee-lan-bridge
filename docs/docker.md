# Docker setup

Run Docker with host networking on the same LAN as your lights. Enable **LAN Control** in
Govee Home and configure Home Assistant's MQTT integration to use the same broker as the bridge.

Prebuilt images (amd64 and arm64) are on Docker Hub as
[`swilli23/govee-lan-bridge`](https://hub.docker.com/r/swilli23/govee-lan-bridge).
Use the `2` tag to stay on the v2 release series.

```yaml
services:
  govee-lan-bridge:
    image: swilli23/govee-lan-bridge:2
    restart: unless-stopped
    network_mode: host
    volumes:
      - /path/to/govee-lan-bridge:/config   # created automatically; devices.toml is generated here
    environment:
      MQTT_HOST: 127.0.0.1
      GOVEE2MQTT_URL: http://127.0.0.1:8056
```

| Variable | Default | Purpose |
|---|---|---|
| `MQTT_HOST` / `MQTT_PORT` | `127.0.0.1` / `1883` | Broker |
| `MQTT_USER` / `MQTT_PASS` | *(none)* | Broker credentials, if required |
| `MQTT_PASS_FILE` | *(none)* | File holding the password instead of `MQTT_PASS` (e.g. `/run/secrets/mqtt_pass`) |
| `GOVEE2MQTT_URL` | `http://127.0.0.1:8056` | govee2mqtt web UI (device list at `/api/devices`). Set to an empty string for native or manual discovery |
| `LAN_DISCOVERY` | `0` | Set to `1` and clear `GOVEE2MQTT_URL` to scan over Govee LAN |
| `CONFIG_PATH` | `/config/devices.toml` | Config file |
| `DISCOVERY_INTERVAL` | `600` | Seconds between discovery refreshes |
| `DISCOVERY_PREFIX` | `homeassistant` | MQTT discovery prefix |
| `BATCH_WINDOW` | `0.15` | Seconds within which commands are merged into one change |
| `MAX_FRAMES_PER_PACKET` | `12` | Commands per LAN packet before splitting |

Replace the volume path and broker settings for your setup. The example uses govee2mqtt
for discovery. To discover lights directly over LAN, set `LAN_DISCOVERY: "1"` and
`GOVEE2MQTT_URL: ""` in the Compose environment. Only one service can listen for discovery
replies on UDP port 4002 on the same host. For manual setup, set `LAN_DISCOVERY: "0"` and
`GOVEE2MQTT_URL: ""`, then create [`devices.toml`](devices.md#devicestoml) in the mounted config directory.
