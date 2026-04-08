import paho.mqtt.client
import json
import time
import random

client = paho.mqtt.client.Client(callback_api_version=paho.mqtt.client.CallbackAPIVersion.VERSION2)

client.connect("localhost", 1883)

client.loop_start()

while True:
    capteur_temp_soufflage = {
        "site_id": "site_001",
        "equipment_id": "cta_001",
        "equipment_type": "AHU",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sensor_id": "TEMP_SOUF_01",
        "sensor_type": "temperature",
        "value": round(random.uniform(16,23), 2),
        "unit": "°C",
        "status": "OK"
        }

    capteur_temp_reprise = {
        "site_id": "site_001",
        "equipment_id": "cta_001",
        "equipment_type": "AHU",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sensor_id": "TEMP_REPR_01",
        "sensor_type": "temperature",
        "value": round(random.uniform(18,25), 2),
        "unit": "°C",
        "status": "OK"
        }
    
    capteur_TS_json = json.dumps(capteur_temp_soufflage, ensure_ascii=False)
    capteur_TR_json = json.dumps(capteur_temp_reprise, ensure_ascii=False)

    client.publish("nexus/site_001/cta_001/sensors/temp_soufflage", capteur_TS_json)
    client.publish("nexus/site_001/cta_001/sensors/temp_reprise", capteur_TR_json)

    print(capteur_TS_json)
    print(capteur_TR_json)
    time.sleep(5)




