# Govee LAN Bridge

Enable **LAN Control** for your lamps in Govee Home. Home Assistant needs its MQTT integration
connected to the same broker as the bridge.

## Configuration

- Leave `mqtt_host` empty to use the Mosquitto broker registered with Supervisor.
- For a separate plain MQTT broker, enter `mqtt_host`, `mqtt_port`, and any required
  `mqtt_username` and `mqtt_password`.
- Set `govee2mqtt_url` to the govee2mqtt web UI's base URL, such as `http://192.0.2.10:8056`.
  The bridge reads the device list from `/api/devices` and records it in `devices.toml`.

You can leave `govee2mqtt_url` empty and create or import `devices.toml` in this app's
public configuration folder. Samba or SSH can get you to `app_configs`
(`addon_configs` on older versions). The subfolder is named after the installed app ID,
such as `local_govee_lan_bridge`. For example:

```toml
[[device]]
sku = "H60B2"
ip = "192.0.2.112"
key = "tree_floor_lamp"
name = "Tree Floor Lamp"
enabled = true
```

Use the lamp's LAN IP. If migrating an existing bridge, copy its `devices.toml` to keep
your entity keys and stop the old bridge before starting this one. If it recorded
the H60B2 as unsupported, set `enabled = true` in its existing entry and remove any
experimental `family` or `segments` overrides to use the built-in profile.

## Controls

The H60B0 publishes its Ripple, Side and Lower sections, eight Side segments and
ripple flow rate. The H60B2 publishes three RGB heads with on/off and brightness.
Both have a whole-lamp light. Segment state reflects commands sent by the bridge.
