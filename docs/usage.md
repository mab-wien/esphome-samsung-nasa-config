# Anpassung und Diagnose

**Deutsch** · [English](usage.en.md)

Gilt für die Konfiguration Samsung EHS Mono HT Quiet. Installation: [README](../README.md#schnellstart)

Module, Schalter und Beispiele stehen in der [README](../README.md#module-einbinden), die Vorlage für die eigene Konfiguration ist
[`esphome/local.example.yaml`](../esphome/local.example.yaml).

## Anpassen

| Einstellung | Mit Modulen, in der eigenen Konfiguration | In einer Einzeldatei |
|---|---|---|
| Board und Pins | `esp32:` und `uart:` | `esp32:` und `uart:` |
| Busadressen | `indoor_address`, `outdoor_address` unter `substitutions` | `samsung_nasa:`, Abschnitt `devices` |
| Sprache | `language: de` oder `en`, gilt für alle Texte | je Sprache eine eigene Datei |
| Module weglassen | `enable_<modul>: false`, Werte für andere Module liest die Konfiguration dann selbst | nicht vorgesehen |
| Eigene Ergänzungen | direkt in der eigenen Konfiguration oder in eigenen Dateien | in der Datei, sie gehen beim nächsten Download verloren |

- **Werte der Module ändern:** mit `!extend` und der id, entfernen mit `!remove`, siehe
  [ESPHome](https://esphome.io/components/packages/). Eigene Änderungen bleiben bei Updates erhalten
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
