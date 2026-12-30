// Energy, run time and starts per mode (heating, DHW, idle, unknown).
// The meter readings of the heat pump (heat 0x4427, electricity 0x8414, kWh) arrive about once a minute. Each increase
// is split by time between the modes that were active since the previous reading. Everything is kept in RAM only:
// after a restart the buckets start at 0 (total_increasing in HA continues), the first reading is
// only the starting point. Defrost counts to the current mode and is also kept separately ("davon Abtauen").
#pragma once
#include <cstdint>

namespace energie_toepfe {

enum Art : uint8_t { HEIZEN = 0, WARMWASSER = 1, PAUSE = 2, UNBEKANNT = 3, ANZAHL = 4 };

struct Zaehler {
  bool hat_stand = false;
  float letzter_stand = 0;
  double zeit_ms[ANZAHL] = {0};  // time per mode since the last meter reading
  double abtau_ms = 0;
  double topf_kwh[ANZAHL] = {0};
  double abtau_kwh = 0;
};

struct Zustand {
  Art art = UNBEKANNT;
  bool abtau = false;
  bool hat_zeit = false;
  uint32_t seit_ms = 0;
  Zaehler zaehler[2];  // 0 = heat, 1 = electricity
  double lauf_ms[ANZAHL] = {0};
  double abtau_lauf_ms = 0;
  uint32_t starts[ANZAHL] = {0};
};

inline Zustand &zustand() {
  static Zustand z;
  return z;
}

// Mode from compressor frequency and 3-way valve; unknown without valid values.
inline Art art_aus(bool hz_gueltig, float hz, bool ventil_gueltig, bool ventil_ww) {
  if (!hz_gueltig) return UNBEKANNT;
  if (hz <= 0) return PAUSE;
  if (!ventil_gueltig) return UNBEKANNT;
  return ventil_ww ? WARMWASSER : HEIZEN;
}

// Credit the elapsed time to the previous state, then take over the new one.
inline void fortschreiben(uint32_t jetzt_ms, Art art, bool abtau) {
  Zustand &z = zustand();
  abtau = abtau && (art == HEIZEN || art == WARMWASSER);
  if (z.hat_zeit) {
    double dt = (double) (uint32_t) (jetzt_ms - z.seit_ms);
    z.lauf_ms[z.art] += dt;
    if (z.abtau) z.abtau_lauf_ms += dt;
    for (auto &c : z.zaehler) {
      c.zeit_ms[z.art] += dt;
      if (z.abtau) c.abtau_ms += dt;
    }
    if (z.art == PAUSE && (art == HEIZEN || art == WARMWASSER)) z.starts[art]++;
  }
  z.art = art;
  z.abtau = abtau;
  z.seit_ms = jetzt_ms;
  z.hat_zeit = true;
}

inline void zeit_zuruecksetzen(Zaehler &c) {
  for (auto &t : c.zeit_ms) t = 0;
  c.abtau_ms = 0;
}

// New meter reading (kWh). Returns true if an increase was split.
inline bool zaehlerstand(int nr, float stand, uint32_t jetzt_ms) {
  Zustand &z = zustand();
  fortschreiben(jetzt_ms, z.art, z.abtau);
  Zaehler &c = z.zaehler[nr];
  if (!(stand > 0)) return false;  // NaN or 0: not a valid reading
  if (!c.hat_stand) {
    c.hat_stand = true;
    c.letzter_stand = stand;
    zeit_zuruecksetzen(c);
    return false;
  }
  double zuwachs = (double) stand - (double) c.letzter_stand;
  if (zuwachs == 0) return false;
  double summe_ms = 0;
  for (double t : c.zeit_ms) summe_ms += t;
  // Step back or implausible jump (> 30 kW over the time since the last reading): start again, split nothing
  if (zuwachs < 0 || zuwachs > 30.0 * summe_ms / 3.6e6 + 0.05) {
    if (zuwachs < 0 && zuwachs > -0.05) return false;  // small rounding variation, keep the old reading
    c.letzter_stand = stand;
    zeit_zuruecksetzen(c);
    return false;
  }
  if (summe_ms <= 0) {
    c.topf_kwh[z.art] += zuwachs;
    if (z.abtau) c.abtau_kwh += zuwachs;
  } else {
    for (int a = 0; a < ANZAHL; a++) c.topf_kwh[a] += zuwachs * c.zeit_ms[a] / summe_ms;
    c.abtau_kwh += zuwachs * c.abtau_ms / summe_ms;
  }
  c.letzter_stand = stand;
  zeit_zuruecksetzen(c);
  return true;
}

inline float kwh(int nr, Art art) { return (float) zustand().zaehler[nr].topf_kwh[art]; }
inline float abtau_kwh(int nr) { return (float) zustand().zaehler[nr].abtau_kwh; }
inline float laufzeit_h(Art art) { return (float) (zustand().lauf_ms[art] / 3.6e6); }
inline float abtau_h() { return (float) (zustand().abtau_lauf_ms / 3.6e6); }
inline float starts(Art art) { return (float) zustand().starts[art]; }

}  // namespace energie_toepfe
