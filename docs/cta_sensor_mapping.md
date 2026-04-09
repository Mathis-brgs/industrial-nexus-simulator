# 🏭 CTA Architecture — Sensor Mapping

Reference document mapping CTA components to simulated sensors.

---

## CTA Schema


---

## CTA Components

```
  AIR NEUF (1)                                                       SOUFFLAGE (2)
      │                                                                   ▲
      ▼                                                                   │
┌──────────┐  ┌────────┐  ┌────────┐  ┌────────┐  ┌────────┐  ┌────────┐
│ Registre │→ │Filtre  │→ │ Roue   │→ │Ventil. │→ │Batt.   │→ │Batt.   │→ SOUFFLAGE
│   (4)    │  │G4 (5)  │  │Récup   │  │  (6)   │  │Chaude  │  │Froide  │
└──────────┘  └────────┘  │ (10)   │  └────────┘  │  (8)   │  │  (7)   │
                          └────────┘               └────────┘  └────────┘
                                │                                   │
                                │                          Thermostat antigel (9)
                                │
  EXTRACTION ← Registre(4) ← Filtre(5) ← Ventilat.(6) ← REPRISE (3)
```

### Sensor Placement (11)
```
[TEMP_EXT]     [TEMP_AN]                 [TEMP_SR]  [TEMP_SOUF] [HYGRO_SOUF] [P_SOUF]
    │              │                     │            │           │          │
    ▼              ▼                     ▼            ▼           ▼          ▼
── AIR NEUF ── REGISTRE ── FILTRE ── ROUE ── VENTIL ── BATT.CH ── BATT.FR ── SOUFFLAGE ──

── EXTRACTION ── REGISTRE ── FILTRE ── VENTIL ── REPRISE ──
                                                    ▲           ▲
                                                    │           │
                                              [TEMP_REP]  [HYGRO_REP]

                              [DETECT_FUMEE] → fermeture registres en cas d'incendie
```

---

## Sensor Mapping

### Temperature Sensors
| Sensor ID       | Location              | Unit | Range       | Setpoint    | Interval |
|-----------------|-----------------------|------|-------------|-------------|----------|
| `TEMP_EXT_01`   | Air extérieur         | °C   | -10 – 40    | 15 (spring) | 30s      |
| `TEMP_AN_01`    | Air neuf (entrée CTA) | °C   | -10 – 40    | 15          | 10s      |
| `TEMP_SR_01`    | Sortie roue récup.    | °C   | -5 – 35     | 17          | 10s      |
| `TEMP_SOUF_01`  | Soufflage (sortie)    | °C   | 12 – 28     | 19          | 5s       |
| `TEMP_REP_01`   | Reprise               | °C   | 14 – 32     | 22          | 5s       |

### Humidity Sensors
| Sensor ID       | Location              | Unit | Range       | Setpoint | Interval |
|-----------------|-----------------------|------|-------------|----------|----------|
| `HYGRO_SOUF_01` | Soufflage             | %HR  | 20 – 80     | 50       | 10s      |
| `HYGRO_REP_01`  | Reprise               | %HR  | 20 – 85     | 55       | 10s      |

### Pressure Sensors
| Sensor ID       | Location              | Unit | Range       | Setpoint | Interval |
|-----------------|-----------------------|------|-------------|----------|----------|
| `DP_G4_01`      | Filtre G4             | Pa   | 30 – 300    | 80       | 30s      |
| `DP_F7_01`      | Filtre F7             | Pa   | 60 – 500    | 120      | 30s      |
| `P_SOUF_01`     | Pression air soufflé  | Pa   | 50 – 500    | 250      | 10s      |
| `P_EG_01`       | Circuit eau glacée    | bar  | 0.5 – 6     | 2.5      | 10s      |

### Power & Speed Sensors
| Sensor ID       | Location              | Unit | Range       | Setpoint | Interval |
|-----------------|-----------------------|------|-------------|----------|----------|
| `VIT_MOT_01`    | Ventilateur           | Hz   | 0 – 55      | 35       | 10s      |
| `DEBIT_SOUF_01` | Débit air soufflé     | m³/h | 0 – 10000   | 5000     | 10s      |
| `P_FROID_01`    | Batterie froide       | kW   | 0 – 120     | 0        | 10s      |
| `P_CHAUD_01`    | Batterie chaude       | kW   | 0 – 150     | 45       | 10s      |

### Safety Sensors
| Sensor ID       | Location              | Unit    | Values      | Action                        |
|-----------------|-----------------------|---------|-------------|-------------------------------|
| `DETECT_FUM_01` | Gaine soufflage       | boolean | 0 / 1       | Fermeture registres (sécurité incendie) |

---

## Physical Correlations (v2)

| If...                          | Then...                              |
|-------------------------------|--------------------------------------|
| `VIT_MOT_01` ↑ (speed up)    | `DEBIT_SOUF_01` ↑ (more airflow)    |
| `DP_G4_01` ↑ (filter clogged)| `DEBIT_SOUF_01` ↓ (restricted flow) |
| `TEMP_EXT_01` ↑ (summer)     | `P_FROID_01` ↑, `P_CHAUD_01` → 0   |
| `TEMP_EXT_01` ↓ (winter)     | `P_CHAUD_01` ↑, `P_FROID_01` → 0   |
| `P_FROID_01` ↑ (cooling on)  | `TEMP_SOUF_01` ↓                    |
| `P_CHAUD_01` ↑ (heating on)  | `TEMP_SOUF_01` ↑                    |
| `DETECT_FUM_01` = 1 (smoke)  | Registres → fermés, ventilateurs → arrêt |

---

## MQTT Topics

Each sensor publishes on:
```
nexus/site_001/cta_001/sensors/{sensor_type}_{location}
```

Subscribe to all sensors:
```
nexus/site_001/cta_001/sensors/#
```
