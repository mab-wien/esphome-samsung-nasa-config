# Anpassung und Diagnose

**Deutsch** · [English](usage.en.md)

Gilt für die Konfiguration Samsung EHS Mono HT Quiet. Installation: [README](../README.md#schnellstart)

Die Pfade gelten für die Module. In einer Einzeldatei stehen diese Einstellungen im Abschnitt `samsung_nasa:`.

## Anpassen

- **Busadressen** in `esphome/packages/nasa/bus.yaml`: Innengerät `20.00.00`, Außengerät `10.00.00`; die Adresse des WLAN-Moduls wird
  selbst erkannt
- **FSV-Texte** in `esphome/packages/nasa/bus.yaml`: `fsv_language: de` oder `en`
- **Module:** Jedes ist in der Hauptdatei eingebunden. Einige verwenden Werte aus anderen Modulen, zum Beispiel `energy.yaml` aus Innen-
  und Außengerät. Wer ein Modul weglässt, muss auch die Verweise darauf entfernen; `config` meldet fehlende. Nur `basic-control.yaml` lässt sich ohne
  weitere Änderung auskommentieren, danach ist die Konfiguration nur lesend
- **Namen:** nach dem ersten Aufspielen in der YAML nicht mehr ändern. Home Assistant erkennt Entitäten am Namen, ein neuer Name ist eine
  neue Entität ohne Verlauf. Andere Anzeigenamen in Home Assistant vergeben

## Diagnose

- **NASA-Kennungen:** Bestätigte Bedeutungen stehen in [`nasa/findings.md`](nasa/findings.md). Alles Unbestätigte heißt „NASA 0x…“
- **Busmitschnitt:** Der Schalter „Debug & Syslog“ sendet die NASA-Logzeilen per Syslog an den Empfänger aus `secrets.yaml`. Er endet nach
  20 Minuten oder bei wenig freiem Speicher. „NASA Rohbytes protokollieren“ sendet stattdessen unveränderte Telegramme. Mitschnitte
  können Seriennummern und MAC-Adressen enthalten
- **Nachlesen:** Tasten im Gerät „WP Service“ lesen Gerätedaten und FSV erneut, danach sind sie kurz gesperrt

## Nicht enthalten

- **Weitere Bedienung** (Sollwerte, Betriebsarten, FSV, Reset) ist bewusst nicht enthalten, diese Werte gibt es nur als Anzeige
- **Zone 2, Kühlbetrieb und Fremdthermostate** gibt es nur als Rohwerte, sie sind an der getesteten Anlage nicht verbaut

Was die Komponente darüber hinaus kann, steht in deren [README](https://github.com/Beormund/esphome-samsung-nasa#readme).
