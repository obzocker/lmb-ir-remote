# Light My Bricks IR for Home Assistant

<img src="custom_components/lmb_remote/brand/icon.png" width="96" alt="An infrared emitter shining into a prism">

**Unofficial community integration.** This project is independently developed and maintained. Light My Bricks has no affiliation with the project and has neither endorsed nor sponsored it. The product name identifies compatible hardware.

Control all 18 buttons on the Light My Bricks 2.0 remote (LMB-RC) with device-page buttons or one Home Assistant remote entity. You'll need Home Assistant Core 2026.12 or later and a Home Assistant infrared emitter aimed at the lighting control board.

## Install

<!-- ha-marketplace:exclude-start -->
[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=obzocker&repository=lmb-ir-remote&category=integration)

To add this repository to the Marketplace, select the badge above, or go to **Settings > Marketplace > Add from link**, enter `https://github.com/obzocker/lmb-ir-remote` and select **Add**. Connect GitHub if prompted.
<!-- ha-marketplace:exclude-end -->

1. **Set up an infrared emitter.** Any emitter that Home Assistant lists as an infrared entity works. To build one, follow [Build an emitter with ESPHome](#build-an-emitter-with-esphome).
2. **Install the integration.** In the Marketplace, open **Light My Bricks IR**, select **Install**, and follow the prompts. When setup asks for an emitter, select yours. If setup does not open, go to **Settings > Devices & services > Add integration** and search for **Light My Bricks IR**.

To switch emitters, open the integration entry and choose **Reconfigure**. If you rename the emitter entity, select it again there to restore the remote and buttons.

### Build an emitter with ESPHome

You need an ESP32 board with RMT support, which most ESP32 chips have, and an IR LED or IR transmitter module on a free GPIO pin, aimed at the control board.

1. In ESPHome Device Builder, create a device for your board, or open an existing one with `api:` enabled. Keep its generated configuration.
2. Add the `remote_transmitter:` and `infrared:` blocks from the [example configuration](examples/nanoc6.yaml) and set `pin:` to your IR LED's GPIO. If the device already has a `remote_transmitter:`, skip that block and set the emitter's `remote_transmitter_id` to the existing transmitter's `id`, adding one if it has none. If it already has an `infrared:` list, append the emitter entry to it.
3. Choose **Install**. A new board needs USB for the first upload; later uploads can use **Wirelessly**.
4. Add the discovered device in Home Assistant through the ESPHome integration. Its infrared entity is the emitter you select when setting up the integration.

The example is the complete configuration of the [confirmed hardware](#confirmed-hardware).

## Use the controls

Open the integration's device page and press **Power toggle** or any of the other 17 handset buttons. Each press sends one IR command.

The remote entity also supports on/off using the same physical toggle. Because the IR link provides no feedback, the integration tracks an assumed power state. It starts as on and is kept across restarts and reloads. Turning on while the state is on, or off while it is off, sends nothing.

### Correct the power state

At first setup, and after a power cut or a power toggle on the original handset, check that the assumed state matches the lights. On the device page under **Configuration**, set **Assumed power** to **On** or **Off** to match. This updates Home Assistant without sending IR.

For automatic correction, use a sensor that can confirm whether the lights are on, or a power-restored event if you have verified that the controller always starts in a particular state. Have the automation call `select.select_option` on **Assumed power**. Quote the option in YAML, because a bare `on` or `off` is read as true or false:

```yaml
action: select.select_option
target:
  entity_id: select.light_my_bricks_assumed_power
data:
  option: "off"
```

## Send a command

In **Developer Tools > Actions**, run this example using the remote entity ID from your integration:

```yaml
action: remote.send_command
target:
  entity_id: remote.light_my_bricks
data:
  command: power_toggle
```

Use `power_toggle` for the physical lights. Other commands include `brightness_up`, `brightness_down`, and `warm_white`. The remote entity's `commands` attribute lists all 18 names. `num_repeats` repeats the whole command list.

## Confirmed hardware

Light My Bricks 2.0 Remote Control Pack (LMB-RC), M5Stack NanoC6 (ESP32-C6) with M5Stack Unit IR (U002) on the Grove port (GPIO2), and Home Assistant Core 2026.12.0. The [example configuration](examples/nanoc6.yaml) is written for this board, uses its built-in IR LED (GPIO3) instead of the Unit IR, and is validated with ESPHome 2026.11.2.

<details>
<summary>Captured NEC codes and standalone ESPHome package</summary>

All codes use ESPHome NEC address `0x7F80`. The [standalone button package](lmb-rc.yaml) exposes the same controls directly from ESPHome. Include it as a package in a device configuration that defines exactly one `remote_transmitter`.

| Handset control | ESPHome NEC command |
| --- | --- |
| Power | `0xE51A` |
| Pause | `0xFD02` |
| Volume up | `0xFE01` |
| Volume down | `0xFB04` |
| Cycle up | `0xFC03` |
| Cycle down | `0xF906` |
| Brightness up | `0xE41B` |
| Brightness down | `0xE01F` |
| Effects left | `0xF609` |
| Effects right | `0xF708` |
| Color red | `0xF30C` |
| Color green | `0xF20D` |
| Color blue | `0xF10E` |
| Color yellow | `0xF00F` |
| Color orange | `0xFF00` |
| Color magenta | `0xE619` |
| Color warm white | `0xF50A` |
| Color cool white | `0xF807` |

</details>
