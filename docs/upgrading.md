# Upgrades and migration

## Moving from Docker to the Home Assistant app

1. Stop the Docker bridge.
2. Copy your existing `devices.toml` to the app's [public configuration folder](home-assistant.md#discovery)
   to preserve your entity keys.
3. If the file lists your H60B2 as unsupported, set its `enabled` to `true` and remove any
   experimental `family` and `segments` overrides to use the built-in profile.
4. Start the app and check the log for your lights and `ready`.

## Upgrading from v1

v1 configured one H60B0 with `LAMP_IP` / `DEVICE_ID` / `DEVICE_NAME`; v2 ignores those and discovers lights
instead, so the lamp's entities get a new key. Remove the old (now unavailable) v1 entities in Home
Assistant, then rename the new ones to the old entity IDs if scenes or dashboards refer to them.
