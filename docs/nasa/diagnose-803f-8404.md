# Diagnose 0x803F und 0x8404

Dauerhaft und ohne Debug empfangen, rein passiv (keine zusätzlichen Busabfragen).

## Entitäten

| Entität (HA) | Inhalt |
|---|---|
| `sensor.wp_nasa_803f` | 0x803F Rohwert |
| `sensor.wp_nasa_8404` | 0x8404 als Gleitkommawert. Verliert bei Werten > 2^24 die unteren Bits, z. B. Bit 1 bei 0x04808202 |
| `sensor.wp_nasa_8404_rohwert_exakt` | 0x8404 als exakte Ganzzahl (Text) |
| `sensor.wp_nasa_8404_hex` | 0x8404 hexadezimal, z. B. `0x00800042` |
| `binary_sensor.wp_nasa_8404_bit_NN` | Einzelbits 01, 06, 09, 13, 15, 16, 18, 23, 26 (nur bisher beobachtete Bits), ohne Funktionsnamen |
| `sensor.wp_nasa_803f_letzter_empfang` | Zeitpunkt des letzten empfangenen Telegramms (Zeitstempel), höchstens einmal pro Minute |
| `sensor.wp_nasa_8404_letzter_empfang` | dito für 0x8404 |

Unbekannt bleibt unbekannt: Die Bit- und Hex-Entitäten haben bis zum ersten Empfang nach einem Neustart keinen Wert, nicht 0.

Dazu passende Werte, die jede Änderung melden (`delta: 0`, keine Glättung):
0x8235 `sensor.wp_fehlercode`, 0x822E `sensor.wp_evi_eev_ansteuerung_rohwert`, 0x8229 `sensor.wp_haupt_eev1`,
0x827A `sensor.wp_verdichter_ueberhitzungsfuehler_dsh1_temperatur`, 0x8238 Frequenz, 0x820A Heißgas, 0x821A Ansaugung,
0x8206/0x8208 Hoch-/Niederdruck, 0x829F/0x82A0 Sättigungstemperaturen.

## Befunde (beobachtet / vermutet / bestätigt)

- 0x827A: Rohwert /10 = K. Mit Hauptsoftware 260310 gleich max(0x820A, 0x8280) − 0x829F (Heißgas oder TOP1 minus Hochdruck-Sättigung); mit 220706 entsprach der Wert 0x820A − 0x829F, eine andere Berechnung ist nicht belegt. Kein Fühler, siehe [Erkenntnisse](erkenntnisse.md#bestätigt).
- 0x8404: beobachtet als Zustands-Bitfeld der Außeneinheit. Vermutet: Bit 26 Freigabe (fehlt in Prohibit), Bit 15 Regelbetrieb, Bit 9 Anforderung, Bit 6 Stillstand. Nicht bestätigt.
- 0x8404 = 0x800040 tritt auch bei Stopp ohne Fehler auf, also nicht E438-spezifisch.
- 0x803F: beobachtet 0 im Normalbetrieb, 32 im E438-Fehlertelegramm, danach 43 bis zum Reset. Bedeutung offen, andere Fehler bisher nicht gesehen.
- **Widerlegt:** automatische Zuordnung von 0x8404 zur „Außeneinheit Bodenheizung Status“ (Bodenwannenheizung). Kein Bit folgt ihr, 0x8404 ändert sich auch bei ausgeschalteter Heizung.
