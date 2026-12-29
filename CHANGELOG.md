# Änderungsprotokoll

**Voraussetzungen:** ESPHome ab 2026.12.0, Home Assistant ab 2026.9. Eine Rückkehr auf ESPHome 2026.11 oder älter setzt
die Zähler „Backup-Heater Energie“ und „Heizstab Energie“ zurück.

## Neu

- Backup-Heater und Heizstab: Leistung, Energie und letzte Laufzeit (berechnet aus Ein/Aus × Nennleistung, FSV 3081/3083)
- In Home Assistant einstellbar: FSV 2091, 2093, 3026, 3032, 4013, 4024 und 4052
- Taste „Heizwasserpumpe auf Automatik“ (hebt eine feste Drehzahl-Vorgabe auf)
- Weitere Rohwerte des Außengeräts für die Diagnose, darunter die EVI-Magnetventile, alle 10 Minuten gelesen
- Diagnosesensoren für 0x0025, 0x828D–0x8292, 0x860A, 0x860D und 0x860F; Lüfter 2 und zweites Invertermodul für andere
  Modelle auskommentiert vorbereitet
- NASA-Rohwerte als eigenes Untergerät, Thermostat-Eingang Zone 1 wieder sichtbar

## Geändert

- Backup-Heater und Heizstab: Leistung schaltet sofort mit dem Status, ohne Bus-Telegramme werden Status und Leistung nach
  10 Minuten unbekannt und die Energie zählt nicht weiter; die Laufzeit wird nur für vollständig gesehene Läufe gemeldet
- Backup-Heater mit zweiter Stufe (FSV 3082) berücksichtigt, an einer zweistufigen Anlage noch nicht geprüft
- Bedeutung vieler NASA-Rohwerte als Kommentar in der YAML, gesicherte Erkenntnisse in `docs/nasa/erkenntnisse.md`
- Busadresse des WLAN-Moduls wird selbst erkannt (`62.xx.xx`, #178); ein Sensor zeigt die aktuelle, denn sie kann wechseln
- Angepasst an ESPHome 2026.12
- Vorlauf-Soll und Vorlaufabweichung rechnen mit dem wirksamen Ziel (0x4202), auch im Thermostatbetrieb
- Komponente `samsung_nasa` auf `0bca5f0`: unvollständige Pakete werden sicher verworfen (#174) und nicht mehr mehrfach
  als Fehler gezählt (#176)

## Entfernt

- Filter-Umgehung für den Fehlercode (0x8235), die Komponente erledigt das inzwischen selbst
