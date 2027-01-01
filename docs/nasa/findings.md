# Bestätigte NASA-Kennungen

**Deutsch** · [English](findings.en.md)

Beobachtet an einer EHS Mono (Inneneinheit AE260RNWMGG, Außeneinheit AE140BXYDGG) über zehn Wochen, Stand Dezember 2026. Hier steht
nur, was Messungen oder Gegenproben belegen; andere Geräte und Firmware-Stände können abweichen. Alles Übrige heißt in der
Konfiguration „NASA 0x…“ und wird nicht gedeutet. Namen und Umrechnungen der übrigen Kennungen, Adressen und Telegrammaufbau
beschreibt die [Komponente](https://github.com/Beormund/esphome-samsung-nasa/blob/main/samsung_nasa_protocol.md).

## Leistung und Energie

| Kennung | Inhalt |
|---|---|
| 0x8411 | Leistungsaufnahme nur des Außengeräts |
| 0x4401 | Schätzung für das Innengerät: Pumpe, Regelung und Nennleistung eingeschalteter Heizer (FSV 3081–3083), keine Messung |
| 0x8413 | 0x8411 + 0x4401 |
| 0x8414 | aufgezähltes 0x8413, durch Abrunden etwa 1 % darunter |
| 0x4426 | Wärmeleistung, berechnet: Volumenstrom × (Tw2 − Tw1) × 4,18 × 0,995 / 60 in kW plus Nennleistung eingeschalteter Heizer; negative Spreizung zählt als 0 |
| 0x4427 | aufgezähltes 0x4426, durch Abrunden etwa 0,6 % darunter |

Backup-Heater und Heizstab sind in 0x8413 und 0x8414 schon enthalten (geprüft: 4387 W = 1355 W + 3032 W). Ihre eigenen
Energiesensoren nicht noch einmal dazuzählen.

## Regelung und Zustände

| Kennung | Inhalt |
|---|---|
| 0x4204 | Vorlauf Tw2 − 2,0 K, interne Regelgröße, kein eigener Fühler |
| 0x408A | 2-Wege-Ventile der beiden Heizkreise: 0 = beide offen, 1 = nur Kreis 2, 2 = nur Kreis 1, 3 = beide zu. Mit einem Heizkreis: 3 = Warmwasser, 2 = Heizen (Betriebsart Heizen), 0 = Heizen in Betriebsart Auto oder Ruhe |
| 0x440E | Bitfeld: Bit 0 = Heizung oder Warmwasser ein, Bit 1 = Thermoanforderung, Bits 8–11 = Betriebsart (4 = Heizen, 14 = Auto-Heizen) |
| 0x440F | Fehlercode in den unteren 16 Bit, darüber ein Zusatzwert mit offener Bedeutung |
| 0x4211 | angeforderte Leistung, 0 oder 120; / 8,6 = 13,95 kW |
| 0x420C | Außentemperatur, wie die Inneneinheit sie verwendet, gleich 0x8204 |
| 0x800D | Lüfter: Normal bei laufendem, Stop bei stehendem Verdichter |
| 0x8247 | Abtauschritt, 255 = keine Abtauung |

## Kältekreis

| Kennung | Inhalt |
|---|---|
| 0x8225 | Sollwert der Kondensationstemperatur im Heizen, Rohwert / 10 = °C |
| 0x8239 | Obergrenze der Verdichterfrequenz in Hz, keine Last |
| 0x827A | DSH1, berechnete Überhitzung in K: max(Heißgas 0x820A, TOP1 0x8280) − Hochdruck-Sättigung 0x829F, kein Fühler |
| 0x8278 | OCT1-Temperatur, Rohwert / 10 = °C |
| 0x821C, 0x82DE | derselbe Fühler am Plattenwärmetauscher |
| 0x8229, 0x822E, 0x82FC | Stellung von Haupt-, EVI- und EVI-Magnetventil in Schritten, 0 bis 2000 |

## Zähler und Bus

| Kennung | Inhalt |
|---|---|
| 0x824C | zählt mit dem Verdichter und beginnt an jeder Abtauung neu, Einheit offen |
| 0x8405 | Betriebsstunden des Verdichters. Der Stand liegt im EEPROM-Modul des Außengeräts und wechselt mit ihm, deshalb `state_class: measurement` |
| 0x22F7 | Auslastung des Busses in % |
| 0x24FC | Telegramme, die das Gerät seit seiner letzten Meldung gesendet hat, keine Spannung |

## Hinweise

- 65535 bzw. 255 heißen meist „nicht vorhanden“. Bei Temperaturen ist 65535 zugleich der gültige Rohwert für −0,1 °C und darf dort
  nicht ausgefiltert werden.
- Der Faktor 8,6 der Leistungsangaben passt zu Rohwerten in 100 kcal/h (1 kW = 860 kcal/h). Geprüft ist er nur an dieser Anlage.
- 0x8234 ist keine Verdampfertemperatur und 0x823F kein Ventilschritt. Was sie bedeuten, ist unbestätigt.
