# Adjustments and diagnostics

[Deutsch](usage.md) · **English**

Applies to the configuration Samsung EHS Mono HT Quiet. Installation: [README](../README.en.md#quick-start)

The paths apply to the modules. In a single file, look for the section `samsung_nasa:`. Entity names are those of the English version.

## Adjusting

- **Bus addresses** in `esphome/packages/nasa/bus.yaml`: indoor unit `20.00.00`, outdoor unit `10.00.00`; the address of the Wi-Fi kit is
  detected automatically
- **FSV texts** in `esphome/packages/nasa/bus.yaml`: `fsv_language: de` or `en`
- **Modules:** each one is included in the main file. Some use values from other modules, for example `energy.yaml` from the indoor and
  outdoor unit. If you leave out a module, also remove the references to it; `config` reports missing ones. Only
  `basic-control.yaml` can be commented out without any other change, the configuration is read-only after that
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
