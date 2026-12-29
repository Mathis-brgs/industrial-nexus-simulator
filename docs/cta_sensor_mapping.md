# 🏭 CTA Architecture — Sensor Mapping

Reference document mapping CTA components to simulated sensors.

---

## CTA Components

```
  AIR NEUF (1)                                                       SOUFFLAGE (2)
      │                                                                   ▲
      ▼                                                                   │
┌──────────┐  ┌────────┐  ┌────────┐  ┌────────┐  ┌────────┐  ┌────────┐
│ Registre │→ │Filtre  │→ │ Roue   │→ │Ventil. │→ │Batt.   │→ │Batt.   │→ SOUFFLAGE
│   (4)    │  │G4+F7(5)│  │Récup   │  │  (6)   │  │Chaude  │  │Froide  │
└──────────┘  └────────┘  │ (10)   │  └────────┘  │  (8)   │  │  (7)   │
                          └────────┘               └────────┘  └────────┘
                                │                                   │
                                │                          Thermostat antigel (9)
                                │
  EXTRACTION ← Registre(4) ← Filtre(5) ← Ventilat.(6) ← REPRISE (3)
```

---

## Sensor Mapping

The range is the measuring range of the sensor: values are limited to it.
The typical value is the one in normal winter operation.

| Sensor ID | Location | Unit | Range | Typical | Interval |
|---|---|---|---|---|---|
| `TEMP_SOUF_01` | Supply air | °C | -20 – 60 | 19 (setpoint) | 5s |
| `TEMP_REP_01` | Return air | °C | -20 – 60 | 22 | 5s |
| `TEMP_EXT_01` | Outdoor air | °C | -20 – 60 | 0 – 10 | 30s |
| `HYGRO_SOUF_01` | Supply air | %RH | 0 – 100 | 20 – 45 | 10s |
| `HYGRO_REP_01` | Return air | %RH | 0 – 100 | 20 – 45 | 10s |
| `DP_G4_01` | G4 filter | Pa | 0 – 500 | 100, alarm above 200 | 30s |
| `DP_F7_01` | F7 filter | Pa | 0 – 500 | 150 | 30s |
| `DEBIT_SOUF_01` | Supply air | m³/h | 0 – 10000 | 5600 | 10s |
| `P_CHAUD_01` | Heating coil | kW | 0 – 150 | 3 – 11 | 10s |
| `P_FROID_01` | Cooling coil | kW | 0 – 120 | 0 | 10s |
| `VIT_MOT_01` | Fan | Hz | 0 – 55 | 35 | 10s |
| `P_EG_01` | Chilled water circuit | bar | 0 – 6 | 2.5 | 10s |

---

## Physical Correlations

| If... | Then... |
|---|---|
| Fan speed ↑ | Airflow ↑, filter pressure drops ↑ |
| G4 filter clogged | G4 pressure drop ↑, airflow ↓ |
| Outdoor temperature ↑ (summer) | Cooling power ↑, heating power → 0 |
| Outdoor temperature ↓ (winter) | Heating power ↑, cooling power → 0 |
| Cooling power ↑ | Chilled water pressure ↓ |
| Supply air < 5 °C | Frost fault: fan stopped until manual reset |

MQTT topics are described in the [README](../README.md#topics-mqtt).

## Not simulated

Dampers, smoke detection, supply air pressure and the temperature after the heat recovery wheel have no sensor of their own.
