# Confirmed NASA ids

[Deutsch](findings.md) · **English**

Observed on an EHS Mono (indoor unit AE260RNWMGG, outdoor unit AE140BXYDGG) over ten weeks, as of December 2026. This page only lists
what measurements or cross-checks prove; other devices and firmware versions may differ. Everything else is named "NASA 0x…" in the
configuration and is not interpreted. Names and conversions of the other ids, addresses and the telegram format are described by the
[component](https://github.com/Beormund/esphome-samsung-nasa/blob/main/samsung_nasa_protocol.md).

## Power and energy

| Id | Content |
|---|---|
| 0x8411 | power consumption of the outdoor unit only |
| 0x4401 | estimate for the indoor unit: pump, control and rated power of active heaters (FSV 3081–3083), not measured |
| 0x8413 | 0x8411 + 0x4401 |
| 0x8414 | 0x8413 added up, about 1 % lower due to rounding down |
| 0x4426 | heat output, calculated: flow rate × (Tw2 − Tw1) × 4.18 × 0.995 / 60 in kW plus rated power of active heaters; a negative difference counts as 0 |
| 0x4427 | 0x4426 added up, about 0.6 % lower due to rounding down |

Backup heater and booster heater are already part of 0x8413 and 0x8414 (checked: 4387 W = 1355 W + 3032 W). Do not add their own
energy sensors again.

## Control and states

| Id | Content |
|---|---|
| 0x4204 | water outlet Tw2 − 2.0 K, internal control value, not a sensor of its own |
| 0x408A | 2-way valves of the two heating zones: 0 = both open, 1 = zone 2 only, 2 = zone 1 only, 3 = both closed. With one zone: 3 = domestic hot water, 2 = heating (mode Heat), 0 = heating in mode Auto, or idle |
| 0x440E | bit field: bit 0 = heating or domestic hot water on, bit 1 = thermo demand, bits 8–11 = mode (4 = heating, 14 = auto heating) |
| 0x440F | error code in the lower 16 bits, above it an additional value with an open meaning |
| 0x4211 | requested capacity, 0 or 120; / 8.6 = 13.95 kW |
| 0x420C | outdoor temperature as used by the indoor unit, same as 0x8204 |
| 0x800D | fan: normal while the compressor runs, stop while it stands still |
| 0x8247 | defrost step, 255 = no defrost |

## Refrigerant circuit

| Id | Content |
|---|---|
| 0x8225 | target of the condensing temperature in heating, raw value / 10 = °C |
| 0x8239 | upper limit of the compressor frequency in Hz, not a load |
| 0x827A | DSH1, calculated superheat in K: max(discharge gas 0x820A, TOP1 0x8280) − high pressure saturation 0x829F, not a sensor |
| 0x8278 | OCT1 temperature, raw value / 10 = °C |
| 0x821C, 0x82DE | the same sensor at the plate heat exchanger |
| 0x8229, 0x822E, 0x82FC | position of main, EVI and EVI solenoid valve in steps, 0 to 2000 |

## Counters and bus

| Id | Content |
|---|---|
| 0x824C | counts with the compressor and restarts at each defrost, unit open |
| 0x8405 | operating hours of the compressor. The value is stored in the EEPROM module of the outdoor unit and changes with it, hence `state_class: measurement` |
| 0x22F7 | bus load in % |
| 0x24FC | telegrams sent by the device since its last report, not a voltage |

## Notes

- 65535 or 255 usually mean "not available". For temperatures, 65535 is also the valid raw value of −0.1 °C and must not be filtered
  out there.
- The factor 8.6 of the capacities fits raw values in 100 kcal/h (1 kW = 860 kcal/h). It was only checked on this unit.
- 0x8234 is not an evaporator temperature and 0x823F is not a valve step. Their meaning is unconfirmed.
