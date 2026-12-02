# Govee LAN Bridge

Control individual segments and sections of supported Govee lights from Home Assistant over
your LAN, without a Govee cloud connection or API key.

## Install as a Home Assistant app

[![Add the Govee LAN Bridge repository to Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FEinMaulwurf%2Fgovee-lan-bridge)

1. Enable **LAN Control** for your lights in the Govee Home app.
2. Connect Home Assistant's **MQTT** integration to your broker. On Home Assistant OS, the bridge
   defaults to the Mosquitto broker registered with Supervisor.
3. Click the button above to add the repository. In the **App Store**, select **Govee LAN Bridge**
   and click **Install**.
4. Click **Start**. The app discovers lights over LAN by default. Check the app log for your
   lights and `ready`, or select **Open Web UI** to see the device inventory.

## Supported lights

| Model | Individual controls |
|---|---|
| **H60B0** Uplighter Floor Lamp | Ripple, Side, and Lower sections, 8 Side segments, and ripple flow rate |
| **H60B2** Tree Floor Lamp | 3 heads with individual power, brightness, and RGB |
| **H6088** RGBIC Cube Wall Sconces | 6 cubes |
| **H61E0** LED Strip Light M1 | 15 segments |
| **H612D** 49.2 ft RGBICW LED Strip Light | 20 segments |

Each model also gets a whole-lamp light in Home Assistant.

## More help

- [Home Assistant app setup](docs/home-assistant.md) for a separate MQTT broker, govee2mqtt, or a local app install
- [Docker setup](docs/docker.md) for standalone installations
- [Device configuration and controls](docs/devices.md) for entity details, segment numbering, and adding a light
- [Upgrades and migration](docs/upgrading.md)
- [Development and protocol notes](docs/development.md)
- [Request support for a light](https://github.com/EinMaulwurf/govee-lan-bridge/issues/new?template=new_device.yml)

Unofficial. [MIT license](LICENSE).
