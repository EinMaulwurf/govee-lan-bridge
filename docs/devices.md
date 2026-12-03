# Device configuration and controls

## devices.toml

The bridge creates this file when it discovers lights and keeps their IP addresses current.
Your edits and comments are preserved.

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

## Adding a light

If your light uses a supported command family, add `family` and, for the `segments` profile, the
segment count to its entry. Set `enabled = true` to expose it to Home Assistant.

```toml
family = "segments"   # lights using the 33 05 15 command family
segments = 10
enabled = true
```

## Home Assistant entities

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
| `light.<key>_lamp` | power, master brightness, RGB, 2700–6500 K |
| `light.<key>_ripple` | top: on/off, brightness, RGB, 2700–6500 K |
| `light.<key>_side` | middle ring (all 8 segments): on/off, brightness, RGB, 2700–6500 K |
| `light.<key>_lower` | down light: on/off, brightness, 2700–6500 K |
| `light.<key>_side_segment_1` … `_8` | each side segment |
| `number.<key>_flow_rate` | rotation speed of the ripple lens, 0–100 (0 ≈ stopped) |

## Light behavior

- **Segments (`segments` profile).** Whole-lamp power, brightness and colour use Govee's standard LAN
  commands. The bridge sends per-segment changes with `ptReal` after any standard commands in the same
  change. Whole-lamp colour applies to every segment. Turning a segment off sets it to black. Turning
  off the last segment switches the lamp off. Turning a segment on powers up the lamp with the saved pattern.
- **H60B0.** Two sections can be on at once. Turning on a third switches off the one that's been on
  longest. The Lamp entity sets RGB on active Ripple and Side sections and white temperature on any active
  section. If no active section supports the requested setting, the Lamp turns on Ripple by default.
  Side segments are diffuse, so a side segment's "off" is minimum brightness. Turning the last lit
  segment off switches the Side section off.
- **H60B2.** Each head uses an RGB frame. The bridge dims a head by scaling its RGB channels and
  turns it off by sending black. Whole-lamp white temperature uses the standard LAN command.
  Head numbering follows the lamp's LAN segment order.
- **Colour temperature and the H60B0 down light.** The bridge clamps temperature to 2700–6500 K
  and sends temperature-only commands for the H60B0 down light's colour settings. Invalid values
  or colour bytes can leave the lamp dark until a valid setting is sent.
- **State is "last set".** The lights can't report segment or section state over LAN, so changes made in
  the Govee app or by govee2mqtt aren't reflected. State is retained in MQTT across restarts.
