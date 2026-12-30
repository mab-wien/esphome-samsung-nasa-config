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

**Read-only:** in the modular version, comment out the line `- !include packages/basic-control.yaml` in
`samsung-ehs-mono-ht-quiet.yaml`. After that the configuration cannot write anything to the unit, these three values are no longer shown.

For now the component comes from a [fork](https://github.com/mab-wien/esphome-samsung-nasa) pinned to a commit, until the pull requests
[#180 to #186](https://github.com/Beormund/esphome-samsung-nasa/pulls) are merged by Beormund.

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

   **Modules**, for your own changes, with German names:

   ```bash
   git clone https://github.com/mab-wien/esphome-samsung-nasa-config.git
   cd esphome-samsung-nasa-config
   cp esphome/secrets.example.yaml esphome/secrets.yaml
   ```

   All other steps are the same. The German single file and the modules give the same entities, you can switch between them at any time.

2. **Fill in `secrets.yaml`:** all fields are needed. `name` consists of lower-case letters, digits and hyphens, and
   `openssl rand -base64 32` creates the `api_key`. Without a syslog server, enter any unused IP address there.
3. **Check hardware and bus addresses:** RS485 module on the NASA bus of the indoor unit, GPIO19 TX, GPIO22 RX, 9600 baud, even parity.
   The YAML uses `20.00.00` for the indoor unit and `10.00.00` for the outdoor unit. In the single file, pins are set under `uart:`,
   addresses under `samsung_nasa:` and the board under `esp32:`, with the modules in
   [`packages/nasa/bus.yaml`](esphome/packages/nasa/bus.yaml) and in the main file.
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

6. **Add it to Home Assistant:** Settings → Devices & services → ESPHome, with the IP address and `api_key`. After a start the ESP first
   reads all values from the bus and only then connects to Wi-Fi, which takes up to four minutes. The device page shows the commit of the
   single file as firmware. With the modules it shows `unversioned`, unless `-s version "$(git rev-parse --short=7 HEAD)"` is added in
   front of `compile`.

**Recovery:** if the ESP cannot be reached after an update, upload a working configuration via USB as in the first installation.

Adjustments and diagnostics are described in [`docs/usage.en.md`](docs/usage.en.md).

## Modular structure

| Path | Content |
|---|---|
| [`esphome/samsung-ehs-mono-ht-quiet.yaml`](esphome/samsung-ehs-mono-ht-quiet.yaml) | main file for EHS Mono HT Quiet, includes all modules |
| [`esphome/packages/core.yaml`](esphome/packages/core.yaml) | operation of the ESP: Wi-Fi, API, OTA, web interface, syslog |
| [`esphome/packages/basic-control.yaml`](esphome/packages/basic-control.yaml) | **the three controls**, device "HP Control" |
| [`esphome/packages/energy.yaml`](esphome/packages/energy.yaml) | power, energy, run times and COP |
| [`esphome/packages/nasa/bus.yaml`](esphome/packages/nasa/bus.yaml) | interface, component, bus addresses and requests |
| [`esphome/packages/nasa/service.yaml`](esphome/packages/nasa/service.yaml) | error codes, device data, firmware versions and buttons to read them again |
| [`esphome/packages/nasa/devices/`](esphome/packages/nasa/devices/) | entities per device: indoor unit with FSVs by group of thousand, outdoor unit, Wi-Fi kit |
| [`esphome/components/energy_buckets/`](esphome/components/energy_buckets/) | splits electricity and heat by mode, included by the main file |
| [`esphome/secrets.example.yaml`](esphome/secrets.example.yaml) | template for credentials |
| [`scripts/`](scripts/) | builds the single files from the modules, checks the configuration, contains the English texts |
| [`.github/workflows/`](.github/workflows/) | checks and release |
| [`docs/`](docs/) | adjustments, diagnostics and confirmed NASA ids |
| [`CHANGELOG.en.md`](CHANGELOG.en.md) | changes for existing users |

Only edit the modules, German is the source. The single files are built from them automatically, the English one with the translation table
[`scripts/translations/en.yaml`](scripts/translations/en.yaml). Your own changes to a downloaded single file need to be made again after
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
