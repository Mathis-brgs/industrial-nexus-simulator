import json
import logging
import time

import paho.mqtt.client as mqtt

import config
from ahu import AirHandlingUnit
from sensor import create_sensors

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

    now = time.localtime()
    ahu = AirHandlingUnit(config.OUTDOOR_AVERAGE, now.tm_hour * 3600 + now.tm_min * 60 + now.tm_sec)
    sensors = create_sensors()
    elapsed = 0

    while True:
        ahu.step(1)
        if client.is_connected():
            for sensor in sensors:
                if sensor.is_due(elapsed):
                    message = sensor.to_dict(ahu, config.SITE_ID, config.EQUIPMENT_ID, config.EQUIPMENT_TYPE)
                    client.publish(f"{config.BASE_TOPIC}/sensors/{sensor.topic}", json.dumps(message, ensure_ascii=False))
        elapsed += 1
        time.sleep(1)


if __name__ == "__main__":
    main()
