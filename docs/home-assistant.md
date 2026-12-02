# Home Assistant app setup

The app runs on Home Assistant OS (amd64 or arm64). Follow the [quick start](../README.md#install-as-a-home-assistant-app)
to install it from the repository. Enable **LAN Control** in Govee Home and connect Home Assistant's
MQTT integration to the same broker as the bridge. The MQTT discovery prefix is `homeassistant`.

## MQTT broker

Open the app's **Configuration** tab. Leave `mqtt_host` blank to use the Mosquitto broker
registered with Supervisor. For a separate broker, enter `mqtt_host`, `mqtt_port`, and any
required `mqtt_username` and `mqtt_password`. Use a plain MQTT listener.

## Discovery

- **Govee LAN.** Keep `lan_discovery` on and `govee2mqtt_url` blank. Stop other apps or
  integrations listening on UDP port 4002 on HAOS, including govee2mqtt when its LAN discovery
  is active.
- **govee2mqtt.** Set `govee2mqtt_url` to the root of its web UI, for example
  `http://192.0.2.10:8056`. The bridge uses its device list.
- **Manual setup.** Turn off `lan_discovery`, leave `govee2mqtt_url` blank, and create
  [`devices.toml`](devices.md#devicestoml) in the app's public configuration folder.
  Look under `app_configs` (called `addon_configs` on older versions) for the installed app ID,
  such as `local_govee_lan_bridge` or the repository-prefixed folder for an App Store install.
  Restart the app after editing the file.

## Device inventory

Select **Open Web UI** on the app page, or turn on **Show in sidebar**. The inventory shows
the model, IP address, and whether the light is enabled in the bridge. The app scans at
startup and every ten minutes. **Refresh** reloads the device list.

## Local installation and updates

Copy the [`govee_lan_bridge`](../govee_lan_bridge) folder into the HAOS local apps share
(`local_apps`, or `addons` on older versions). In **Settings → Apps → Install app**, use the
menu to check for updates, then install **Govee LAN Bridge** under **Local apps**.

To update a local installation, copy the new version of the app folder over the existing one,
check for updates in the App Store, and select **Update**. The app keeps its settings and
`devices.toml`. See [Upgrades and migration](upgrading.md) if you are moving from Docker.
