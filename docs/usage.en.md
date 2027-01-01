# Adjustments and diagnostics

[Deutsch](usage.md) · **English**

Applies to the configuration Samsung EHS Mono HT Quiet. Installation: [README](../README.en.md#quick-start)

Modules, switches and examples are in the [README](../README.en.md#including-the-modules), the template for your own configuration is
[`esphome/local.example.yaml`](../esphome/local.example.yaml).

## Adjusting

| Setting | With modules, in your own configuration | In a single file |
|---|---|---|
| Board and pins | `esp32:` and `uart:` | `esp32:` and `uart:` |
| Bus addresses | `indoor_address`, `outdoor_address` under `substitutions` | `samsung_nasa:`, section `devices` |
| Language | `language: de` or `en`, applies to all texts | one file per language |
| Leaving out modules | `enable_<module>: false`, the configuration then reads values needed by other modules itself | not intended |
| Your own additions | directly in your own configuration or in your own files | in the file, they are lost with the next download |

- **Changing values of the modules:** with `!extend` and the id, removing with `!remove`, see
  [ESPHome](https://esphome.io/components/packages/). Your own changes are kept with updates
- **Names:** do not change them in the YAML after the first upload. Home Assistant recognises entities by their name, so a new name is a
  new entity without history. Set other display names in Home Assistant

## Diagnostics

- **NASA ids:** confirmed meanings are listed in [`nasa/findings.en.md`](nasa/findings.en.md). Everything unconfirmed is named "NASA 0x…"
- **Bus log:** the switch "Debug & Syslog" sends the NASA log lines via syslog to the receiver set in `secrets.yaml`. It ends after
  20 minutes or when free memory is low. "Log NASA Raw Bytes" sends unmodified telegrams instead. Logs can contain serial
  numbers and MAC addresses
- **Reading again:** buttons on the device "HP Service" read device data and FSVs again and are locked for a short time afterwards

## Not included

- **Other controls** (targets, modes, FSVs, reset) are left out on purpose, these values are read-only
- **Zone 2, cooling and third-party thermostats** are available as raw values only, they are not installed on the tested unit

What else the component can do is described in its [README](https://github.com/Beormund/esphome-samsung-nasa#readme).
