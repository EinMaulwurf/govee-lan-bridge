# govee-lan-bridge

[![Docker Hub](https://img.shields.io/docker/v/swilli23/govee-lan-bridge?sort=semver&label=docker%20hub&logo=docker)](https://hub.docker.com/r/swilli23/govee-lan-bridge)
[![Image size](https://img.shields.io/docker/image-size/swilli23/govee-lan-bridge/2?logo=docker)](https://hub.docker.com/r/swilli23/govee-lan-bridge)
[![Tests and image](https://github.com/SamWiIIiams/govee-lan-bridge/actions/workflows/docker-publish.yml/badge.svg)](https://github.com/SamWiIIiams/govee-lan-bridge/actions/workflows/docker-publish.yml)

Per-section and per-segment control of Govee lights from Home Assistant, **LAN only**: no Govee cloud,
no API key, no internet connection.

Govee's documented LAN API only controls a light as a whole. This bridge sends the lights' own segment
and section commands over LAN (`ptReal`) and exposes them to Home Assistant through MQTT discovery. It
discovers lights directly over Govee's LAN protocol or through [govee2mqtt](https://github.com/wez/govee2mqtt).
It saves their addresses in `devices.toml` and keeps using that inventory between scans.

## Supported lights
| Model | Profile | Entities |
|---|---|---|
| **H60B0** Uplighter Floor Lamp | `sections` | whole lamp; Ripple, Side, Lower sections; 8 Side segments; flow rate |
| **H60B2** Tree Floor Lamp | `tree` | whole lamp; 3 heads with individual power, brightness, and RGB |
| **H6088** RGBIC Cube Wall Sconces | `segments` (6) | whole lamp; one light per cube |
| **H61E0** LED Strip Light M1 | `segments` (15) | whole lamp; one light per segment |
| **H612D** 49.2 ft RGBICW LED Strip Light | `segments` (20) | whole lamp; one light per segment |

Other lights using the same command families can be added in the config file without code changes
(see [Adding a light](#adding-a-light)).

Each light gets a whole-lamp light (`light.<key>_lamp`), so you can disable govee2mqtt's entity for it
and use the bridge alone. Native discovery uses the model and the last four digits of the device ID
(e.g. `h6088_1a2b`). With govee2mqtt discovery, the key comes from the device name and room when
available. The room also becomes the device's suggested area in Home Assistant. Rename entities
in Home Assistant as you like.

### Segment numbering
On the H61E0 strip, segment 1 is the end nearest the power/data input and the numbers
increase away from it. Segments 7–10 have blend zones between them, so they cover a longer run of the strip
and colours there fade into each other; 1–6 and 11–15 are equal-length, directly adjacent blocks. On the H6088
it's the opposite: cube 1 is the one farthest from the power input. The H612D is two runs from one controller:
segments 1–10 are one run and 11–20 the other, each numbered from the controller outward.

### H60B0 entities
| Entity | Controls |
|---|---|
| `light.<key>_lamp` | power, master brightness |
| `light.<key>_ripple` | top: on/off, brightness, RGB, 2700–6500 K |
| `light.<key>_side` | middle ring (all 8 segments): on/off, brightness, RGB, 2700–6500 K |
| `light.<key>_lower` | down light: on/off, brightness, 2700–6500 K |
| `light.<key>_side_segment_1` … `_8` | each side segment |
| `number.<key>_flow_rate` | rotation speed of the ripple lens, 0–100 (0 ≈ stopped) |

## Requirements
- Lights with **LAN Control** enabled in the Govee Home app
- An MQTT broker with Home Assistant's MQTT integration (discovery prefix `homeassistant`)
- Home Assistant OS (amd64 or arm64), or Docker with host networking on the same LAN as the lights

## Run

### Home Assistant OS

[![Add the Govee LAN Bridge repository to Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FEinMaulwurf%2Fgovee-lan-bridge)

After adding the repository, select **Govee LAN Bridge** in the App Store and choose **Install**.

For a local installation, copy the [`govee_lan_bridge`](govee_lan_bridge) folder into the HAOS local apps share
(`local_apps`, or `addons` on older versions). In **Settings → Apps → Install app**, use the
menu to check for updates, then install **Govee LAN Bridge** under **Local apps**.

To update a local installation, copy the new version of the app folder over the existing one,
check for updates in the app store, and select **Update**. The app keeps its settings and
`devices.toml`.

Open the app's **Configuration** tab. Leave `mqtt_host` blank to use the Mosquitto broker
registered with Supervisor. For a separate broker, enter its host, port and credentials. Use the
same broker in Home Assistant's MQTT integration.

For native discovery, keep `lan_discovery` on and `govee2mqtt_url` blank. Stop other apps or
integrations listening on UDP port 4002 on HAOS, including govee2mqtt when its LAN discovery is active.
Start the bridge and check its log for the detected lamps and `ready`. To keep using govee2mqtt
for discovery, set `govee2mqtt_url` to the root of its web UI, such as `http://192.0.2.10:8056`.
Select **Open Web UI** on the app page to view the inventory, or turn on **Show in sidebar**.

For manual setup, turn off `lan_discovery`, leave `govee2mqtt_url` blank, and create `devices.toml` in the
app's public configuration folder (`app_configs/local_govee_lan_bridge` for a local
install, or the matching repository-prefixed folder for an app-store install). The share may
be called `addon_configs`. Restart the app after editing. If you're migrating from Docker,
copy over your existing `devices.toml` to preserve your entity keys and stop the old bridge
before starting the app. If that file already lists an H60B2 as unsupported, set its
`enabled` to `true` and remove any experimental `family` and `segments` overrides.

### Docker

Prebuilt images (amd64 and arm64) are on Docker Hub as
[`swilli23/govee-lan-bridge`](https://hub.docker.com/r/swilli23/govee-lan-bridge); no build needed.
Use the `2` tag to get v2 updates without future breaking changes.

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

| Variable | Default | |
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

## devices.toml
The bridge creates this file when it discovers lights and keeps their IP addresses current.
Your edits and comments are preserved. (The bridge
starts as root only to make the config folder writable, then runs as an unprivileged user.)

```toml
[[device]]
id = "AA:BB:CC:DD:EE:FF:00:11"   # Govee device ID (stable; identifies the light)
sku = "H6088"
ip = "192.0.2.182"               # updated automatically
key = "bedroom_sconces"          # entity ID prefix
name = "Bedroom Sconces"         # device name in Home Assistant
enabled = true
```

- Changing a light's `key` creates new entities. To get friendlier entity IDs, it's usually easier to
  rename the entities in Home Assistant.
- Lights without a profile are recorded with `enabled = false`.
- Several lights of the same model are independent: each has its own entities, state and command queue.
- If discovery finds no lights, the bridge runs from this file.

### Adding a light
For a light the bridge doesn't know yet, add `family` (and `segments`) to its entry and enable it:
```toml
family = "segments"   # lights using the 33 05 15 command family
segments = 10
enabled = true
```

## Behaviour
- **Scenes apply atomically.** Commands for a light arriving within 150 ms are merged into one change
  and sent in one packet, whatever order Home Assistant sends them in.
- **Packet size.** The lights accepted 18 `ptReal` commands per packet in testing but dropped 24 **entirely**;
  the bridge sends at most 12 per packet.
- **Pacing.** Each command keeps a light busy for a moment, and a packet arriving while it is busy can be
  silently dropped, whether it's a `ptReal` packet or a standard command right after one. In testing, 50 ms
  spacing lost packets and 100 ms still lost one in about nine mixed sequences; 150 ms lost none. So the bridge
  sends every command to a light in order and at least 150 ms apart, and bundles frames into as few packets
  as possible.
- **Segments (`segments` profile).** Whole-lamp power, brightness and colour use Govee's standard LAN
  commands (documented, reflected in the light's own status, and never dropped when sent back-to-back);
  `ptReal` is used only for per-segment changes, sent after any standard commands in the same change.
  The whole-lamp light repaints every segment; segment lights control one each. A segment's "off" is **black**, which is a true off. Turning the last segment off switches the
  lamp off; turning one on while the lamp is off powers it on with the saved pattern.
- **H60B0.** Two sections can be on at once: turning on a third switches off the one that's been on
  longest. Side segments are diffuse, so a side segment's "off" is minimum brightness. Turning the last lit
  segment off switches the Side section off.
- **H60B2.** Each head uses an RGB frame. The bridge dims a head by scaling its RGB channels and
  turns it off by sending black. Whole-lamp white temperature uses the standard LAN command.
  Head numbering follows the lamp's LAN segment order.
- **Safety:** colour temperatures are clamped to 2700–6500 K, and the H60B0's down light never receives
  colour bytes. Either mistake can black out the lamp until a valid setting is sent.
- **State is "last set".** The lights can't report segment or section state over LAN, so changes made in
  the Govee app or by govee2mqtt aren't reflected. State is retained in MQTT across restarts.

## Upgrading from v1
v1 configured one H60B0 with `LAMP_IP` / `DEVICE_ID` / `DEVICE_NAME`; v2 ignores those and discovers lights
instead, so the lamp's entities get a new key. Remove the old (now unavailable) v1 entities in Home
Assistant, then rename the new ones to the old entity IDs if scenes or dashboards refer to them.

## Protocol notes
Commands are standard 20-byte Govee frames (data, zero padding, XOR checksum), sent base64-encoded in a
LAN `ptReal` message to UDP port 4003. Several frames can go in one message's `command` array.

**All lights** (the bridge uses these for the H60B0; segment lights use the standard `turn` / `brightness` / `colorwc` commands instead)
| Function | Frame data |
|---|---|
| Power on/off | `33 01 01` / `33 01 00` |
| Master brightness | `33 04 <1-100>` |

**`segments` family (H6088, H61E0, H612D)**: the mask is 1 byte per 8 segments (1–3 bytes), little-endian; bit n = segment n+1
| Function | Frame data |
|---|---|
| Segment colour | `33 05 15 01 RR GG BB 00 00 00 00 00 <mask>` |
| Segment temperature | `33 05 15 01 00 00 00 KK KK 00 00 00 <mask>` (Kelvin big-endian) |
| Segment brightness | `33 05 15 02 <1-100> <mask>` (mask right after the value) |
| Segment off | colour `00 00 00` (brightness 0 only dims) |

**H60B0**
| Function | Frame data |
|---|---|
| Section on/off (1 Ripple, 2 Side, 3 Lower) | `33 30 <sec> 01` / `33 30 <sec> 00` |
| Ripple colour / temperature | `33 05 2c 01 01 RR GG BB KK KK` (`00 00` for plain colour) |
| Ripple brightness | `33 05 2c 01 02 <1-100>` |
| Ripple flow rate | `33 05 2c 01 03 <0-100>` |
| Side colour / temperature | `33 05 2c 02 01 RR GG BB KK KK <segment mask>` |
| Side brightness | `33 05 2c 02 02 <1-100> <segment mask>` (`ff` = all) |
| Lower temperature | `33 05 2c 03 01 KK KK` (**no** RGB bytes) |
| Lower brightness | `33 05 2c 03 02 <1-100>` |

H60B0 commands were derived from the Govee Home app's Bluetooth traffic; all commands were verified on real
hardware over LAN.

The H60B2 head profile uses the two-byte segment mask and RGB brightness scaling documented by
[govee2mqtt-segment-control](https://github.com/alexluckett/govee2mqtt-segment-control/blob/main/docs/SEGMENT_CONTROL.md).

## Tests
```
python test_bridge.py      # Python 3.11+
```
Checks every frame byte-for-byte against captured or live-verified commands, plus each profile's rules,
the scene batching and the config file handling. It runs offline, and the GitHub Action
runs it before publishing an image.

## Contributing
Have a Govee light that isn't supported yet? [Request support for it](../../issues/new?template=new_device.yml):
the form asks for the details needed to add it (model, what the Govee app can control, and whether you can run
a few short visual tests). Many lights share a command family, so a new model is often just a profile.
Pull requests with a new profile and its tests are welcome too.

## Disclaimer
Unofficial and not affiliated with or endorsed by Govee. It uses undocumented LAN commands, which a
firmware update could change. Invalid settings can leave a light dark until a valid setting is sent (see
Behaviour); no permanent effects were seen in testing. Use at your own risk.

## License
MIT. See [LICENSE](LICENSE).
