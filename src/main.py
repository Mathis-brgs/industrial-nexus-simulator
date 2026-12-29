import json
import logging
import time

import paho.mqtt.client as mqtt

import config
from sensor import Sensor

log = logging.getLogger("simulator")


def on_connect(client, userdata, flags, reason_code, properties):
    log.info("Connected to the broker: %s", reason_code)


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    # connect_async + loop_start: paho retries in the background until the broker answers
    client.reconnect_delay_set(min_delay=1, max_delay=30)
    client.connect_async(config.MQTT_HOST, config.MQTT_PORT)
    client.loop_start()

    sensors = {
        "temp_soufflage": Sensor("TEMP_SOUF_01", "temperature", "°C", "soufflage", 12, 28, 19, 5),
        "temp_reprise": Sensor("TEMP_REP_01", "temperature", "°C", "reprise", 14, 32, 22, 5),
    }

    while True:
        if client.is_connected():
            for topic, sensor in sensors.items():
                message = sensor.to_dict(config.SITE_ID, config.EQUIPMENT_ID, config.EQUIPMENT_TYPE)
                client.publish(f"{config.BASE_TOPIC}/sensors/{topic}", json.dumps(message, ensure_ascii=False))
        time.sleep(5)


if __name__ == "__main__":
    main()
