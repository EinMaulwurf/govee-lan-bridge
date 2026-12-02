# Development and protocol notes

## Protocol notes

Commands are standard 20-byte Govee frames (data, zero padding, XOR checksum), sent base64-encoded in a
LAN `ptReal` message to UDP port 4003. Several frames can go in one message's `command` array.

### Whole-lamp frames

The bridge uses these frames for the H60B0. Segment lights use the standard `turn`,
`brightness`, and `colorwc` LAN commands.

| Function | Frame data |
|---|---|
| Power on/off | `33 01 01` / `33 01 00` |
| Master brightness | `33 04 <1-100>` |

### Segments family (H6088, H61E0, H612D)

The little-endian mask uses one byte per eight segments (1–3 bytes). Bit n controls segment n+1.

| Function | Frame data |
|---|---|
| Segment colour | `33 05 15 01 RR GG BB 00 00 00 00 00 <mask>` |
| Segment temperature | `33 05 15 01 00 00 00 KK KK 00 00 00 <mask>` (Kelvin big-endian) |
| Segment brightness | `33 05 15 02 <1-100> <mask>` (mask right after the value) |
| Segment off | colour `00 00 00` (brightness 0 only dims) |

### H60B0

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

H60B0 commands were derived from the Govee Home app's Bluetooth traffic and verified on real hardware over LAN.

The H60B2 head profile uses the two-byte segment mask and RGB brightness scaling documented by
[govee2mqtt-segment-control](https://github.com/alexluckett/govee2mqtt-segment-control/blob/main/docs/SEGMENT_CONTROL.md).

## Scene batching and packet timing

- **Scene batching.** Commands for a light arriving within the default 150 ms window are merged into
  one change. The bridge splits frame batches that exceed the packet limit.
- **Packet size.** In testing, lights accepted packets with 18 `ptReal` frames and dropped packets
  with 24 frames. The bridge caps packets at 12 frames by default.
- **Pacing.** Each command keeps a light busy for a moment, and a packet arriving while it is busy can be
  silently dropped, whether it's a `ptReal` packet or a standard command right after one. In testing, 50 ms
  spacing lost packets and 100 ms still lost one in about nine mixed sequences; 150 ms lost none. So the bridge
  sends every command to a light in order and at least 150 ms apart, and bundles frames into as few packets
  as possible.

## Runtime permissions

The bridge starts as root to make the config folder writable, then runs as an unprivileged user.

## Tests

```
python3 test_bridge.py      # Python 3.11+
```
Checks every frame byte-for-byte against captured or live-verified commands, plus each profile's rules,
the scene batching and the config file handling. It runs offline, and the GitHub Action
runs it before publishing an image.

## Contributing

The [device support request form](https://github.com/EinMaulwurf/govee-lan-bridge/issues/new?template=new_device.yml)
asks for the model, what the Govee app can control, and whether you can run a few short visual tests.
Many lights share a command family, so adding a model often takes only a new profile.
Pull requests with a new profile and its tests are welcome too.

## Disclaimer

Govee LAN Bridge is an unofficial project. It uses undocumented LAN commands that firmware updates
could change. Invalid settings can leave a light dark until a valid setting is sent. Testing showed
no permanent effects. Use at your own risk. See [Light behavior](devices.md#light-behavior).
