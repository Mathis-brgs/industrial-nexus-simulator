# 🏭 Industrial Nexus — Simulateur CTA

Simulateur Python d'une **Centrale de Traitement d'Air (CTA)** pour un jumeau numérique GTB.

Génère des données capteurs réalistes (température, hygrométrie, pression, débit) et les publie en temps réel via **MQTT**.

## 🏗️ Architecture

```
┌─────────────────────────┐        ┌──────────────┐
│   Simulateur Python     │──MQTT─▶│  Mosquitto   │──▶ Backend Go (autre repo)
│   - 12 capteurs CTA     │        │  (broker)    │
│   - Scénarios de panne  │        └──────────────┘
│   - Buffer SQLite        │
└─────────────────────────┘
```

## 📦 Stack

- **Python 3.11+**
- **paho-mqtt** : client MQTT
- **Docker Compose** : Mosquitto broker + simulateur
- **SQLite** : buffer offline
- **Streamlit** : dashboard scénarios

## 🚀 Quickstart

### Prérequis
- Python 3.11+
- Docker Desktop

### Lancer le broker MQTT
```bash
docker run -d --name mosquitto -p 1883:1883 eclipse-mosquitto mosquitto -c /mosquitto-no-auth.conf
```

### Installer les dépendances
```bash
pip install -r requirements.txt
```

### Lancer le simulateur
```bash
python src/main.py
```

## 📡 Capteurs simulés

| Capteur | Unité | Plage normale | Fréquence |
|---------|-------|---------------|-----------|
| Température soufflage | °C | 16–22 | 5s |
| Température reprise | °C | 18–26 | 5s |
| Température extérieure | °C | -10–40 | 30s |
| Hygrométrie soufflage | %HR | 40–60 | 10s |
| Hygrométrie reprise | %HR | 30–70 | 10s |
| ΔP filtre G4 | Pa | 50–200 | 30s |
| ΔP filtre F7 | Pa | 80–350 | 30s |
| Débit air soufflage | m³/h | 2000–8000 | 10s |
| Puissance calorifique | kW | 0–150 | 10s |
| Puissance frigorifique | kW | 0–120 | 10s |
| Vitesse moteur | Hz | 20–50 | 10s |
| Pression eau glacée | bar | 1.5–4 | 10s |

## 📂 Structure du projet

```
src/
├── main.py              # Point d'entrée
├── config.py            # Configuration (broker, topics, intervalles)
├── sensors/             # Modèles de capteurs
│   ├── __init__.py
│   ├── base.py          # Classe abstraite Sensor
│   └── cta.py           # Capteurs spécifiques CTA
├── scenarios/           # Scénarios de panne
│   ├── __init__.py
│   └── cta_scenarios.py
├── mqtt/                # Client MQTT + buffer
│   ├── __init__.py
│   └── client.py
└── utils/
    ├── __init__.py
    └── physics.py       # Formules physiques CTA
tests/
├── test_sensors.py
├── test_scenarios.py
└── test_physics.py
```

## 📝 Topics MQTT

```
nexus/{site_id}/{equipment_id}/sensors/{sensor_type}
nexus/{site_id}/{equipment_id}/alarms/{alarm_type}
nexus/{site_id}/{equipment_id}/scenarios/trigger
```

## 📄 Licence

MIT