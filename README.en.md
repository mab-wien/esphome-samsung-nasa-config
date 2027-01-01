# esphome-samsung-nasa-config

[Deutsch](README.md) · **English**

ESPHome example configurations for Samsung devices on the NASA bus (RS485), local in Home Assistant: read values and three
basic controls.

They are based on the ESPHome component **[Beormund/esphome-samsung-nasa](https://github.com/Beormund/esphome-samsung-nasa)**. This
repository only contains configurations for it; the component itself is loaded during the build.

> [!WARNING]
> The configuration sends on the internal bus of the device and can switch off heating and domestic hot water. Use it at your own risk and
> read [Safety](#safety) first.

## Example configurations

| System | Status | YAML DE | YAML EN |
|---|---|---|---|
| [Samsung EHS Mono HT Quiet](#samsung-ehs-mono-ht-quiet) | ✅ Tested | [Download](https://github.com/mab-wien/esphome-samsung-nasa-config/releases/latest/download/samsung-ehs-mono-ht-quiet-de.yaml) | [Download](https://github.com/mab-wien/esphome-samsung-nasa-config/releases/latest/download/samsung-ehs-mono-ht-quiet-en.yaml) |
| Samsung EHS Mono R290 | Contributions welcome | – | – |
| Samsung EHS Split | Contributions welcome | – | – |
| Samsung Air Conditioner | Contributions welcome | – | – |

| Status | Meaning |
|---|---|
| Tested | successfully tested on real hardware |
| Review requested | configuration available, review wanted |
| Testers wanted | hardware tests pending |
| Contributions welcome | no configuration yet, contributions welcome |

The downloads are complete single files. With every change they are built again from the modules in the folder [`esphome/`](esphome/),
compiled and published as the [latest release](https://github.com/mab-wien/esphome-samsung-nasa-config/releases/latest). They only need
your own `secrets.yaml`, see [Quick start](#quick-start).

> [!IMPORTANT]
> Choose the language before the first upload. Both files contain the same values but different entity names. If you change it later, Home
> Assistant creates new entities without the previous history, and dashboards and automations need to be adapted.

## Samsung EHS Mono HT Quiet

| | Tested with |
|---|---|
| Outdoor unit | AE140BXYDGG |
| Indoor unit | AE260RNWMGG (ClimateHub) |
| Wi-Fi kit | MIM-H04EN, not required |
| ESP32 | M5Stack Atom with RS485 module |
| Software | ESPHome 2026.12.3 (at least 2026.12.0), Home Assistant 2026.12 |

Home Assistant shows sub-devices, here with the names of the English version:

| Sub-device | Content |
|---|---|
| HP Control | **Controls:** heating on/off, domestic hot water on/off, water law offset −5 to +5 K |
| HP Indoor Unit | water outlet and inlet, flow rate, domestic hot water, targets, mode, pump, 3-way valve, electric heaters |
| HP Outdoor Unit | compressor, fan, pressures, temperatures, injection valves, defrost |
| HP Energy | power, electricity and heat per mode, run times, compressor starts, COP |
| HP Service | error code, model, serial numbers, firmware versions |
| FSV 1xxx to 6xxx | field settings, display only |
| NASA … | diagnostic values and raw values without a confirmed meaning |

Energy and COP are partly calculated and do not replace an electricity or heat meter.

The three controls are the only write access. Everything else, including every FSV, is only read. The ESP writes nothing on its own, not
even after a restart, and takes the states from the bus.

**Read-only:** with `enable_control: false`, see [Use cases](#3-read-only). After that the configuration cannot write anything to the unit,
these three values are no longer shown.

The component comes directly from [Beormund](https://github.com/Beormund/esphome-samsung-nasa), pinned to a commit of the branch `test`.

## Quick start

You need Docker, a Wi-Fi network with WPA3 and Home Assistant.

1. **Get the files**, in one of two ways:

   **Single file**, to get started:

   ```bash
   mkdir -p samsung-ehs/esphome && cd samsung-ehs
   # German version: -de.yaml instead of -en.yaml
   curl -fL -o esphome/samsung-ehs-mono-ht-quiet.yaml https://github.com/mab-wien/esphome-samsung-nasa-config/releases/latest/download/samsung-ehs-mono-ht-quiet-en.yaml
   curl -fL -o esphome/secrets.yaml https://raw.githubusercontent.com/mab-wien/esphome-samsung-nasa-config/main/esphome/secrets.example.yaml
   ```

   **Modules**, for your own changes:

   ```bash
   mkdir -p samsung-ehs/esphome && cd samsung-ehs
   curl -fL -o esphome/samsung-ehs-mono-ht-quiet.yaml https://raw.githubusercontent.com/mab-wien/esphome-samsung-nasa-config/main/esphome/local.example.yaml
   curl -fL -o esphome/secrets.yaml https://raw.githubusercontent.com/mab-wien/esphome-samsung-nasa-config/main/esphome/secrets.example.yaml
   ```

   All other steps are the same. Then adjust `name` and `friendly_name` in the YAML. The same modules give the same entities as the single
   file, which also has the raw values, the web interface and diagnostics via syslog.

2. **Fill in `secrets.yaml`:** the single file needs all fields, the modules only `wifi_ssid`, `wifi_password` and `api_key`. `name`
   consists of lower-case letters, digits and hyphens, and `openssl rand -base64 32` creates the `api_key`. Without a syslog server, enter
   any unused IP address there.
3. **Check hardware and bus addresses:** RS485 module on the NASA bus of the indoor unit, GPIO19 TX, GPIO22 RX, 9600 baud, even parity.
   The YAML uses `20.00.00` for the indoor unit and `10.00.00` for the outdoor unit. Pins are set under `uart:` and the board under
   `esp32:`. Other addresses are set under `samsung_nasa:` in the single file, with the modules as `indoor_address` and `outdoor_address`.
4. **Validate and compile**

   ```bash
   docker run --rm -v "$PWD/esphome:/config" esphome/esphome:2026.12.3 config samsung-ehs-mono-ht-quiet.yaml
   docker run --rm -v "$PWD/esphome:/config" esphome/esphome:2026.12.3 compile samsung-ehs-mono-ht-quiet.yaml
   ```

5. **Upload:** via USB the first time, via Wi-Fi (OTA) afterwards

   ```bash
   # USB
   docker run --rm --device=/dev/ttyUSB0 -v "$PWD/esphome:/config" esphome/esphome:2026.12.3 upload samsung-ehs-mono-ht-quiet.yaml --device /dev/ttyUSB0
   # OTA
   docker run --rm --network host -v "$PWD/esphome:/config" esphome/esphome:2026.12.3 upload samsung-ehs-mono-ht-quiet.yaml --device <IP address>
   ```

6. **Add it to Home Assistant:** Settings → Devices & services → ESPHome, with the IP address and `api_key`. With the single
   file, the ESP first reads all values from the bus after a start and only then connects to Wi-Fi, which takes up to four minutes. The
   device page shows the commit of the single file as firmware.

**Recovery:** if the ESP cannot be reached after an update, upload a working configuration via USB as in the first installation.

Adjustments and diagnostics are described in [`docs/usage.en.md`](docs/usage.en.md).

## Including the modules

The modules are on GitHub, your own configuration stays local. The local file has the board, pins, Wi-Fi, API, OTA, the versions and the
choice of modules. Updates of the modules do not change it.

Template: [`esphome/local.example.yaml`](esphome/local.example.yaml). The essential part:

```yaml
substitutions:
  nasa_version: "ad805b7c2f6d01ef7a7fe81e9122d997b6a1da87"  # Beormund/esphome-samsung-nasa
  config_version: "main"                                    # this repository
  language: en
external_components:
  - source: github://Beormund/esphome-samsung-nasa@${nasa_version}
    components: [samsung_nasa]
packages:
  - url: https://github.com/mab-wien/esphome-samsung-nasa-config
    ref: ${config_version}
    files: [esphome/samsung-ehs-mono-ht-quiet.yaml]
```

| Switch | Default | Content |
|---|---|---|
| `enable_base` | `true` | component, bus addresses, time. `false` if your configuration already has `samsung_nasa` |
| `enable_indoor` | `true` | indoor unit: water circuit, hot water, targets, mode |
| `enable_outdoor` | `true` | outdoor unit: compressor, fan, refrigerant circuit, defrost |
| `enable_energy` | `true` | power, electricity and heat per mode, run times, COP, overall state |
| `enable_service` | `true` | error codes, device data, firmware versions |
| `enable_fsv` | `true` | all FSVs, display only |
| `enable_control` | `true` | **the three controls** |
| `enable_nasa` | `false` | about 220 raw values for diagnostics |

A module that is switched off is not compiled and creates neither entities nor a sub-device in Home Assistant. The modules do not depend on
each other: `energy` reads missing values itself if `indoor`, `outdoor` or `fsv` is switched off.

**Versions:** the component and the modules are chosen separately. `main` and `test` change, ESPHome fetches them again once a day at most
(`refresh`). For a build that always stays the same, enter a commit for both. Tested together:

| Modules | Component | ESPHome |
|---|---|---|
| `main` | `ad805b7c2f6d01ef7a7fe81e9122d997b6a1da87` | 2026.12.3 |

The last release 2026.10.0 of the component is not sufficient yet, the modules need features from its branch `test`.

## Use cases

Each snippet belongs in your own local file. If a section such as `sensor:` or `packages:` already exists there, add the entries to it. All
snippets are checked with ESPHome on every change.

### 1. Getting started with all modules

Copy [`local.example.yaml`](esphome/local.example.yaml), create `secrets.yaml` with the Wi-Fi credentials and `api_key`, check board and pins, build.
Without a file of your own, use the [single file](#quick-start).

### 2. Another ESP32, other pins

The board, the pins and the direction pin of an RS485 module are in the local file only:

```yaml
esp32:
  board: esp32-s3-devkitc-1
  variant: esp32s3
uart:
  tx_pin: GPIO17
  rx_pin: GPIO18
samsung_nasa:
  nasa_client:
    flow_control_pin: GPIO16  # only for modules with DE/RE
```

### 3. Read-only

Without the module `control` the configuration cannot write anything to the unit:

```yaml
substitutions:
  enable_control: false
```

### 4. Single modules only

Here the indoor unit, outdoor unit and energy remain:

```yaml
substitutions:
  enable_service: false
  enable_fsv: false
  enable_control: false
```

### 5. Your own values and calculations

Read more NASA ids or calculate with existing values. The ids are in the modules and stay stable:

```yaml
sensor:
  - platform: samsung_nasa
    message: 0x4203  # meaning according to the component, unconfirmed here
    nasa_device_id: samsung_indoor
    name: 'My Room Temperature'
    id: my_room_temperature
  - platform: template
    name: 'My Heat Output'
    unit_of_measurement: kW
    update_interval: 30s
    lambda: 'return id(water_flow).state * (id(water_out).state - id(water_in).state) * 0.0698f;'
```

### 6. Your own local files

Move additions to a file of your own and include it. `!extend` and `!remove` also change or remove entities of the modules:

```yaml
# my/diagnostics.yaml
button:
  - platform: template
    name: 'Read Water Temperatures'
    on_press:
      - samsung_nasa.request_read:
          id: [water_in, water_out]
```

```yaml
packages:
  - !include my/diagnostics.yaml
```

### 7. Several heating zones with one file

One file, included several times with different values:

```yaml
# my/zone.yaml
sensor:
  - platform: samsung_nasa
    message: ${msg_room}
    nasa_device_id: ${indoor_id}
    name: 'Zone ${zone} Room Temperature'
    id: zone_${zone}_room
  - platform: samsung_nasa
    message: ${msg_outlet}
    nasa_device_id: ${indoor_id}
    name: 'Zone ${zone} Water Outlet'
    id: zone_${zone}_outlet
```

```yaml
packages:
  - !include
    file: my/zone.yaml
    vars: {zone: 1, msg_room: 0x4203, msg_outlet: 0x42D8}  # meaning according to the component, unconfirmed here
  - !include
    file: my/zone.yaml
    vars: {zone: 2, msg_room: 0x42D4, msg_outlet: 0x42D9}  # meaning according to the component, unconfirmed here
```

Ready-made packages by Beormund, for example a `packages/zone.yaml` with a climate card, are included in the same way. They usually expect
`nasa_device_1` as the indoor unit: then set `indoor_id: nasa_device_1` under `substitutions`. Other ids a package needs, such as
`heating_status`, belong in the local file. Such climate cards write to the unit.

### 8. Adding to an existing configuration

If `samsung_nasa` is already set up, include single modules directly and pass the ids of your devices. UART, component and board stay as
they are. The German modules have no `en/` in the path:

```yaml
packages:
  - url: https://github.com/mab-wien/esphome-samsung-nasa-config
    ref: main
    files:
      - path: esphome/packages/en/energy/main.yaml
        vars: {indoor_id: nasa_device_1, outdoor_id: nasa_device_2, enable_fsv: true}  # the FSV values come from the second module
      - path: esphome/packages/en/fsv/main.yaml
        vars: {indoor_id: nasa_device_1}
```

| Parameter | Needed by | Default |
|---|---|---|
| `indoor_id` | all | `samsung_indoor` |
| `outdoor_id` | `indoor`, `outdoor`, `energy`, `service`, `nasa` | `samsung_outdoor` |
| `wifikit_id` | `service`, `nasa` | `samsung_wifikit`, device with the address `62.xx.xx` |
| `time_id` | `service`, `nasa` | `ha_time`, a clock of the platform `homeassistant` |
| `controller_id`, `client_id` | `nasa` | `samsung_nasa_controller`, `samsung_nasa_client` |
| `enable_fsv`, `enable_indoor`, … | `energy`, `service`, `indoor`, `nasa` | `false`, set to `true` if the named module is included directly as well |

If ESPHome reports `ID … redefined`, your configuration already has that id. Remove the duplicate sensor of the module with `sensor:` and
`- id: !remove fsv_2011`, your own entity stays. For FSVs without an id of their own and for device data also set `structure_reads: true`
under `samsung_nasa`. If you use several modules directly, it is easier to include the main file with `enable_base: false` and the ids under
`substitutions`.

### 9. Your own climate control

Switch off the module `control` so that nothing exists twice, and add your own control. It writes to the unit, see [Safety](#safety):

```yaml
substitutions:
  enable_control: false
switch:
  - platform: samsung_nasa
    message: 0x4065
    nasa_device_id: samsung_indoor
    id: my_dhw_power
    internal: true
number:
  - platform: samsung_nasa
    message: 0x4235
    nasa_device_id: samsung_indoor
    id: my_dhw_target
    internal: true
climate:
  - platform: samsung_nasa
    name: 'Hot Water'
    power_switch_id: my_dhw_power
    current_temp_sensor_id: warm_water
    target_temp_number_id: my_dhw_target
```

### 10. Your own components

More components go next to the one by Beormund. Enter `samsung_nasa` only once:

```yaml
external_components:
  - source: my_components  # local folder or github://…
    components: [my_component]
my_component:
```

## Modular structure

| Path | Content |
|---|---|
| [`esphome/samsung-ehs-mono-ht-quiet.yaml`](esphome/samsung-ehs-mono-ht-quiet.yaml) | main file: all modules with their switches, without hardware and network |
| [`esphome/local.example.yaml`](esphome/local.example.yaml) | template for your own configuration, gets the modules from GitHub |
| [`esphome/complete.yaml`](esphome/complete.yaml) | complete configuration for the M5Stack Atom from a local copy, basis of the single files |
| [`esphome/packages/`](esphome/packages/) | one folder with `main.yaml` per module: `base`, `indoor`, `outdoor`, `energy`, `service`, `fsv`, `control`, `nasa` |
| [`esphome/packages/esp/`](esphome/packages/esp/), [`boards/`](esphome/packages/boards/) | only for `complete.yaml`: operation of the ESP (Wi-Fi, API, OTA, web interface, syslog), board and pins |
| [`esphome/packages/en/`](esphome/packages/en/) | English version of all modules, generated automatically |
| [`esphome/components/energy_buckets/`](esphome/components/energy_buckets/) | splits electricity and heat by mode, loaded by the module `energy` |
| [`esphome/secrets.example.yaml`](esphome/secrets.example.yaml) | template for credentials |
| [`scripts/`](scripts/) | builds the single files and the English modules, checks all variants, contains the English texts |
| [`.github/workflows/`](.github/workflows/) | checks and release |
| [`docs/`](docs/) | adjustments, diagnostics and confirmed NASA ids |
| [`CHANGELOG.en.md`](CHANGELOG.en.md) | changes for existing users |

Only edit the German modules. The single files and the English modules are built from them with `scripts/build-standalone.py` and the
translation table [`scripts/translations/en.yaml`](scripts/translations/en.yaml). Your own changes to a downloaded single file need to be made again after
every new download.

## Safety

- **Heating off:** space heating stays off until it is switched on again. In frost the building can cool down and pipes can freeze
- **DHW off:** the tank is no longer heated. If it stays off for long, keep hygiene (legionella) in mind
- **Water law offset:** shifts the water outlet target permanently. Higher values need more electricity, lower values may heat too little
- **Automations:** all three act at once, also when triggered by an automation, a voice assistant or the web interface
- **Read requests:** the ESP keeps requesting values on the NASA bus. Even read requests can disturb the communication, for example if the wiring is
  wrong
- **Not transferable:** ids, value ranges, scaling and bus addresses differ between models and firmware versions. Check all values on your
  own device
- **Your own extensions:** other writing entities (`number`, `select`, `switch`, `climate`) can change settings, cause faults or damage the
  device

The [safety notes of the component](https://github.com/Beormund/esphome-samsung-nasa#readme) apply as well. Use at your own risk.

## Experimental area

Functions with a higher risk are not part of the standard configuration or of the downloads. They are only published as separate modules
that you include deliberately, and only once their effect is fully understood. None is released at the moment.

## Contributing

Configurations for other models, improvements, reviews and test results are welcome, as an
[issue](https://github.com/mab-wien/esphome-samsung-nasa-config/issues) or pull request. Helpful information:

- model numbers of the indoor and outdoor unit and their firmware versions
- ESPHome version and hardware used
- what was checked and how, for example against the wired remote controller or a meter

Please do not publish credentials, serial numbers, MAC addresses or personal data, not even in logs and screenshots. NASA ids without a
confirmed meaning have the neutral name "NASA 0x…" here.

## Documentation and sources

- [Adjustments and diagnostics](docs/usage.en.md)
- [Confirmed NASA ids](docs/nasa/findings.en.md)
- [Changelog](CHANGELOG.en.md)

Thanks to:

- **[Beormund/esphome-samsung-nasa](https://github.com/Beormund/esphome-samsung-nasa)** (Apache-2.0): the component with most of the ids,
  names and conversions. It also names the earlier work of
  [esphome_samsung_hvac_bus](https://github.com/omerfaruk-aran/esphome_samsung_hvac_bus)
- [EHS-Sentinel](https://github.com/echoDaveD/EHS-Sentinel) (MIT): comparison of names of single ids
- [ESPHome](https://esphome.io) (MIT, C++ part GPLv3): firmware and build tool

Names and value ranges of the FSVs come from the user manual of the manufacturer, in our own words.

## License

Copyright 2026 Mark Abe. Configuration and documentation are licensed under the [Apache License 2.0](LICENSE) (SPDX: `Apache-2.0`),
without warranty and with a limitation of liability as far as the law permits (sections 7 and 8 of the license). Projects and
libraries loaded during the build keep their own licenses. No trademark rights are granted.

Independent community project, not affiliated with or endorsed by Samsung. "Samsung" and model names only describe the devices;
trademarks belong to their owners. The repository contains no manuals, service documents or firmware of the manufacturer.
