import paho.mqtt.client
import json
import time
import random
from sensor import Sensor

client = paho.mqtt.client.Client(callback_api_version=paho.mqtt.client.CallbackAPIVersion.VERSION2)

client.connect("localhost", 1883)

client.loop_start()

capteur_temp_soufflage = Sensor("TEMP_SOUF_01", "temperature", "°C", "soufflage", 12, 25, 19, 5)
capteur_temp_reprise = Sensor("TEMP_REPR_01", "temperature", "°C", "reprise", 16, 28, 21, 5)

while True:

    # Build message from sensor attributes
    message_soufflage = {
        "site_id": "site_001",
        "equipment_id": "cta_001",
        "equipment_type": "AHU",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sensor_id": capteur_temp_soufflage.sensor_id,
        "sensor_type": capteur_temp_soufflage.sensor_type,
        "value": capteur_temp_soufflage.tick(),
        "unit": capteur_temp_soufflage.unit,
        "status": "OK"
    }

    message_reprise = {
        "site_id": "site_001",
        "equipment_id": "cta_001",
        "equipment_type": "AHU",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sensor_id": capteur_temp_reprise.sensor_id,
        "sensor_type": capteur_temp_reprise.sensor_type,
        "value": capteur_temp_reprise.tick(),
        "unit": capteur_temp_reprise.unit,
        "status": "OK"
    }

    capteur_TS_json = json.dumps(message_soufflage, ensure_ascii=False)
    capteur_TR_json = json.dumps(message_reprise, ensure_ascii=False)

    client.publish("nexus/site_001/cta_001/sensors/temp_soufflage", capteur_TS_json)
    client.publish("nexus/site_001/cta_001/sensors/temp_reprise", capteur_TR_json)

    print(capteur_TS_json)
    print(capteur_TR_json)
    time.sleep(5)




