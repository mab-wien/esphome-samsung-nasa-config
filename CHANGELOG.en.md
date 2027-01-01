# Changelog

[Deutsch](CHANGELOG.md) · **English**

Only changes that affect existing users. Everything else is in the commit history.

## Current

**Requirement:** ESPHome 2026.12.0 or later. Going back to older versions resets the counters "Backup-Heater Energie" and "Heizstab
Energie".

- **Include modules from GitHub:** `samsung-ehs-mono-ht-quiet.yaml` now contains all modules with switches, in German or English, and can be
  included in your own configuration, also in an existing one. The template is `local.example.yaml`, see
  [Including the modules](README.en.md#including-the-modules)
- **If you build from a clone,** use `complete.yaml` instead of `samsung-ehs-mono-ht-quiet.yaml` now. Entities and values stay the same.
  The single files keep their names
- **New sensor "Overall State":** Heating, DHW, Cooling, Defrost, Pump Only or Idle
- **Board and pins** are in your own configuration, for `complete.yaml` in `packages/boards/`. If you have adapted them, transfer the
  values there
- **Component directly from Beormund** instead of the fork. Entities and values stay the same. If you use `preset: true` in your own
  additions, remove this line: the conversion is always active now
- **Flow sensor voltage (0x42E8):** the own filter `multiply: 0.1` is gone, the component now converts the value correctly itself.
  The displayed value stays the same
- **Three controls:** the configuration is no longer read-only. Heating on/off, DHW on/off and water law offset (−5 to +5 K) are in the new
  device "WP Steuerung" and act on the unit, see [Safety](README.en.md#safety). Home Assistant replaces the previous read-only values of
  these three with new entities (`switch` and `number` instead of `binary_sensor` and `sensor`). To stay read-only, set `enable_control: false`
- **`esphome-samsung-hvac-bus_ro.yaml` is gone** without a replacement, see [Switching to modules](#switching-to-modules)
- **Values without a function on the tested unit** are now created as disabled entities in Home Assistant, before they were missing
- **Four values are now disabled by default** (NASA 0x4206, NASA 0x422B, NASA 0x4284, NASA 0x42D4): the tested unit only provides the placeholders −50 °C or
  65535. This applies to new installations, existing entities stay as they are
- **New repository name:** `esphome-samsung-nasa-config`, formerly `home-assistant-samsung-ehs-control`. GitHub redirects old links.
  Update your own clones: `git remote set-url origin https://github.com/mab-wien/esphome-samsung-nasa-config.git`
- **Modules instead of one large YAML:** see [Switching to modules](#switching-to-modules)
- **Single files:** complete YAML without modules as a download, in German and now also in English, see
  [Quick start](README.en.md#quick-start)
- **Firmware version:** Home Assistant shows the commit of the configuration on the device page, for example
  `5a5ceff (ESPHome 2026.12.3)`, and the project `samsung-ehs-mono-ht-quiet` by `mab-wien` instead of the board
- **Neutral names:** ids without a confirmed meaning are named "NASA 0x…", see [Renamed entities](#renamed-entities)
- **FSV texts in German**, for example "Nur Thermostat" instead of "Thermostat On/Off Only". Adjust automations that compare such texts.
  `language: en` provides English texts
- **FSV 5011 to 5019** are now called "Abwesenheit (Outing-Modus)" instead of "Smart Grid", the old name was wrong. The values are the same
- **FSV 4054, 4062, 4063, 5033 and 6041** show the text of the setting instead of a code number. Home Assistant therefore creates
  them as new text sensors, the old sensors can be deleted
- **Documentation** in German and English, comments in the YAML in English. `energie_toepfe.h` is now
  `components/energy_buckets/energy_buckets.h`, delete the old file

## Switching to modules

The split itself does not change entities, names or requests.

- **With `git`:** after `git pull`, build with `complete.yaml`. This file contains the three controls
- **Files downloaded one by one:** use the German single file from the [Quick start](README.en.md#quick-start) and keep your own
  `secrets.yaml`, or copy the whole folder `esphome/` again, including `packages/`. The main file alone is not enough
- **Your own changes:** move them to the matching module, the split is described in the [README](README.en.md#modular-structure)
- **ESPHome Device Builder:** delete the old YAML file, otherwise the device is shown twice

## As of 30 December 2026 and earlier

- The public version only reads. Control, adjustable FSVs and the reset and service buttons are gone; targets, modes and on/off are
  available as read-only values
- Entities are spread over sub-devices. entity_ids and history are kept if Home Assistant is running during the upload. Remove the empty
  device "NASA Rohwerte (Diagnose)" only with a later upload, otherwise Home Assistant deletes entities still assigned to it
- Power, energy and run time for backup heater and booster heater
- High and low pressure in bar (gauge pressure)
- "Durchflusssensor Messsignal (NASA)" shows raw value / 100 instead of raw value / 10, older values are ten times as high
- 0x440F only shows the error code, the whole value is in "NASA 0x440F Rohwert"
- OTA uses the API key, `ota_password` is no longer needed
- License: Apache License 2.0

## Renamed entities

Home Assistant creates a new entity for a new name, the old one is no longer available. There are two ways:

- **Keep the history:** after the upload, delete the old entity and give the new one the old entity_id in its settings. Dashboards and
  automations continue to work
- **Keep the old name:** before the upload, put the previous `name:` back into your own YAML, and also unit and filters where the values
  have changed

| Before | Now | Values |
|---|---|---|
| Raum Solltemperatur | NASA 0x4201 | raw value, ten times as high |
| Raumtemperatur | NASA 0x4203 | without the correction of −1.4 K |
| Inneneinheit Wärmetauscher Austrittstemperatur | NASA 0x4206 | |
| Zone 2 Raumtemperatur | NASA 0x42D4 | |
| Warmwasser Betriebsart | NASA 0x4066 | |
| Vorlauftemperatur als Regelreferenz aktiv | NASA 0x406F | |
| NASA 0x4069 IN_THERMOSTAT1 | NASA 0x4069 | |
| FSV Laden und Speichern Status | NASA 0x4125 | |
| Leistung absolut Innengerät | NASA 0x4212 | |
| FSV 5011 to 5019 - Smart Grid … | FSV 5011 to 5019 - Abwesenheit (Outing-Modus) … | |
| FSV 5071 Rohwert (0x4280) | NASA 0x4280 | |
| Fehlerhistorie Innengerät | NASA 0x461E | |
| Fehlerhistorie … lesen (button) | NASA 0x461E lesen | |
| Außeneinheit Servicebetriebsart Code | NASA 0x8000 | |
| Außeneinheit Servicebetriebsart | NASA 0x8000 Text | texts of the component |
| Kältemittel Flüssigkeitsventil Status | NASA 0x8019 | |
| Plattenwärmetauscher Zusatzheizung Status | NASA 0x80D7 | |
| Außeneinheit gemeldete Leistung | NASA 0x8240 | |
| Ölausgleich Schritt | NASA 0x8245 | |
| Installationsleistung Außengerät | NASA 0x8287 | |

Already renamed as of 30 December 2026:

| Before | Now | Values |
|---|---|---|
| Verdichter Last | Verdichter Frequenzobergrenze | Hz, was never a load |
| Außeneinheit Spannung | Außengerät gesendete Telegramme | was never a voltage |
| Automatische Reinigung | NASA 0x4111 | |
| Leisebetrieb Status | NASA 0x4046 | |
| Angeforderte Austrittstemperatur | NASA 0x4202 | |
| Heißgas Soll Heizen Innengerät Rohwert | NASA 0x422B | |
| Inneneinheit Leistungsaufnahme (NASA) | NASA 0x4284 | |
| Heizanteil Außengerät | NASA 0x8231 | |
| Regelzustand Code | NASA 0x8233 | |
| Verdampfer Temperatur | NASA 0x8234 | raw value, ten times as high |
| Haupt-EEV Schritt | NASA 0x823F | |
| Sicherheitsstart Schritt | NASA 0x8248 | |
| Innengeräte Gesamtkapazität 1 und 2 | NASA 0x82A8, NASA 0x82A9 | |
| HR-Bypass-EEV | NASA 0x82E8 | |
