# Änderungsprotokoll

**Voraussetzungen:** ESPHome ab 2026.12.0, Home Assistant ab 2026.9. Eine Rückkehr auf ESPHome 2026.11 oder älter setzt
die Zähler „Backup-Heater Energie“ und „Heizstab Energie“ zurück.

## Neu

- Backup-Heater und Heizstab: Leistung, Energie und letzte Laufzeit (berechnet aus Ein/Aus × Nennleistung, FSV 3081/3083)
- In Home Assistant einstellbar: FSV 2091, 2093, 3026, 3032, 4013, 4024 und 4052
- Taste „Heizwasserpumpe auf Automatik“ (hebt eine feste Drehzahl-Vorgabe auf)
- Weitere Rohwerte des Außengeräts für die Diagnose, darunter die EVI-Magnetventile, alle 10 Minuten gelesen
- NASA-Rohwerte als eigenes Untergerät, Thermostat-Eingang Zone 1 wieder sichtbar

## Geändert

- Angepasst an ESPHome 2026.12
- Vorlauf-Soll und Vorlaufabweichung rechnen mit dem wirksamen Ziel (0x4202), auch im Thermostatbetrieb
- Komponente `samsung_nasa` auf `ddf2e87`: unvollständige Pakete werden sicher verworfen (#174) und nicht mehr mehrfach
  als Fehler gezählt (#176)

## Entfernt

- Filter-Umgehung für den Fehlercode (0x8235), die Komponente erledigt das inzwischen selbst
