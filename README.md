# Industrial Nexus : simulateur de centrale de traitement d'air

Ce programme Python simule une centrale de traitement d'air (CTA) et publie ses 12 capteurs en temps réel via MQTT. Il régule la température de soufflage comme le ferait un automate, et permet de déclencher des pannes à distance.

```mermaid
flowchart LR
    subgraph Simulateur Python
        PI[Régulation PI] --> M[Modèle physique<br>de la CTA]
        M --> PI
        M --> C[12 capteurs<br>+ bruit de mesure]
        M --> A[2 alarmes]
    end
    C -- mesures --> B[(Mosquitto<br>broker MQTT)]
    A -- changements d'état --> B
    B -- pannes, réarmement --> M
```

## Démarrer

Avec Docker :

```bash
docker compose up --build
```

Dans un autre terminal, afficher tous les messages :

```bash
docker compose exec mosquitto mosquitto_sub -t 'nexus/#' -v
```

Sans Docker pour le simulateur (Python 3.11 ou plus récent) :

```bash
docker compose up -d mosquitto
pip install -r requirements.txt
python src/main.py
```

## Déclencher une panne

```bash
# Le filtre G4 s'encrasse en 2 minutes
docker compose exec mosquitto mosquitto_pub -t nexus/site_001/cta_001/scenarios/trigger -m '{"scenario": "filter_clogging"}'

# -5 °C dehors, roue de récupération et eau chaude en panne
docker compose exec mosquitto mosquitto_pub -t nexus/site_001/cta_001/scenarios/trigger -m '{"scenario": "frost"}'

# Réparer la cause, puis réarmer
docker compose exec mosquitto mosquitto_pub -t nexus/site_001/cta_001/scenarios/trigger -m '{"scenario": "normal"}'
docker compose exec mosquitto mosquitto_pub -t nexus/site_001/cta_001/commands/reset -n
```

| Panne | Effet | Alarme |
|---|---|---|
| Filtre G4 encrassé | La perte de charge monte, le débit baisse | `filtre_g4`, non bloquante : la centrale continue |
| Risque de gel | Le soufflage passe sous 5 °C | `antigel`, bloquante : la centrale s'arrête jusqu'au réarmement manuel |

Réarmer sans avoir réparé la cause redémarre la centrale, puis le défaut se déclenche à nouveau.

## Fonctionnement

- **Régulation :** un régulateur PI maintient le soufflage à 19 °C. Une sortie positive ouvre la batterie chaude, une sortie négative la batterie froide. Un anti-emballement de l'intégrale évite les dépassements après une saturation.
- **Récupération :** la roue récupère jusqu'à 60 % de l'écart entre l'air repris et l'air extérieur, sans dépasser la consigne.
- **Débit et filtres :** le débit suit la vitesse du ventilateur, et la perte de charge des filtres suit le carré du débit.
- **Air extérieur :** la température suit un cycle sur 24 h autour d'une moyenne réglable.
- **Connexion :** si le broker est absent ou redémarre, la simulation continue et le client se reconnecte seul. Les mesures de la coupure ne sont pas conservées.

Le modèle est volontairement simplifié : il donne des ordres de grandeur et des réactions cohérentes, pas un dimensionnement. L'encrassement d'un filtre, qui prend des mois en réalité, est accéléré.

## Capteurs

| Topic (`…/sensors/`) | Mesure | Unité | Fréquence |
|---|---|---|---|
| `temp_soufflage` | Température de soufflage | °C | 5 s |
| `temp_reprise` | Température de reprise | °C | 5 s |
| `temp_exterieure` | Température extérieure | °C | 30 s |
| `hygro_soufflage` | Hygrométrie de soufflage | %HR | 10 s |
| `hygro_reprise` | Hygrométrie de reprise | %HR | 10 s |
| `dp_filtre_g4` | Perte de charge du filtre G4 | Pa | 30 s |
| `dp_filtre_f7` | Perte de charge du filtre F7 | Pa | 30 s |
| `debit_soufflage` | Débit d'air soufflé | m³/h | 10 s |
| `puissance_chaud` | Puissance de la batterie chaude | kW | 10 s |
| `puissance_froid` | Puissance de la batterie froide | kW | 10 s |
| `vitesse_moteur` | Vitesse du ventilateur | Hz | 10 s |
| `pression_eau_glacee` | Pression d'eau glacée | bar | 10 s |

## Topics MQTT

| Topic | Sens | Contenu |
|---|---|---|
| `nexus/{site}/{centrale}/sensors/{capteur}` | publié | Mesure en JSON |
| `nexus/{site}/{centrale}/alarms/{alarme}` | publié, conservé par le broker | État de l'alarme, à chaque changement |
| `nexus/{site}/{centrale}/status` | publié, conservé par le broker | `online` ou `offline` |
| `nexus/{site}/{centrale}/scenarios/trigger` | reçu | `{"scenario": "normal"}`, `"filter_clogging"` ou `"frost"` |
| `nexus/{site}/{centrale}/commands/reset` | reçu | Réarmement, message vide |

Exemple de mesure :

```json
{"site_id": "site_001", "equipment_id": "cta_001", "equipment_type": "AHU", "timestamp": "2026-12-29T19:30:05Z", "sensor_id": "TEMP_SOUF_01", "sensor_type": "temperature", "location": "soufflage", "value": 19.04, "unit": "°C", "status": "OK"}
```

## Configuration

| Variable | Défaut | Rôle |
|---|---|---|
| `MQTT_HOST`, `MQTT_PORT` | `localhost`, `1883` | Adresse du broker |
| `SITE_ID`, `EQUIPMENT_ID` | `site_001`, `cta_001` | Identifiants utilisés dans les topics |
| `OUTDOOR_AVERAGE` | `5` | Température extérieure moyenne, en °C. `30` simule l'été |

Le broker fourni n'a pas d'authentification et n'écoute que sur la machine locale. Il ne doit pas être exposé sur internet tel quel.

## Structure

```
src/
├── main.py            # Boucle temps réel, MQTT, alarmes
├── ahu.py             # Modèle physique de la centrale et pannes
├── pi_controller.py   # Régulateur PI
├── sensor.py          # Les 12 capteurs et le format des messages
└── config.py          # Variables d'environnement
tests/                 # Tests pytest, lancés à chaque pull request
docs/                  # Emplacement et plage de chaque capteur
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Licence

[MIT](LICENSE)
