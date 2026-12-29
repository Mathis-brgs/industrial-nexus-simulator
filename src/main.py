"""Entry point: runs the AHU model in real time and connects it to MQTT."""
import json
import logging
import queue
import signal
import time

import paho.mqtt.client as mqtt

import config
from ahu import AirHandlingUnit
from sensor import create_sensors, utc_timestamp

log = logging.getLogger("simulator")

STATUS_TOPIC = f"{config.BASE_TOPIC}/status"
SCENARIO_TOPIC = f"{config.BASE_TOPIC}/scenarios/trigger"
RESET_TOPIC = f"{config.BASE_TOPIC}/commands/reset"

# topic: (AirHandlingUnit attribute, severity, message shown to the operator)
ALARMS = {
    "filtre_g4": ("filter_alarm", "warning", "Filtre G4 encrassé, à remplacer"),
    "antigel": ("frost_fault", "blocking", "Risque de gel, centrale arrêtée, réarmement manuel requis"),
}


class Simulator:
    def __init__(self, client, ahu):
        self.client = client
        self.ahu = ahu
        self.sensors = create_sensors()
        self.elapsed = 0
        self.published_alarms = {}

        # MQTT callbacks run in paho's network thread. They only fill this queue,
        # so the model is modified by the main thread alone.
        self.events = queue.Queue()
        client.on_connect = self.on_connect
        client.on_message = self.on_message

    def on_connect(self, client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            log.error("Connection refused by the broker: %s", reason_code)
            return
        log.info("Connected to the broker")
        client.subscribe([(SCENARIO_TOPIC, 1), (RESET_TOPIC, 1)])
        client.publish(STATUS_TOPIC, "online", qos=1, retain=True)
        self.events.put(("connected", None))

    def on_message(self, client, userdata, message):
        self.events.put((message.topic, message.payload))

    def handle_events(self):
        while not self.events.empty():
            topic, payload = self.events.get()
            if topic == "connected":
                self.published_alarms.clear()  # publish every alarm state again
            elif topic == RESET_TOPIC:
                self.ahu.reset_fault()
                log.info("Reset requested, unit %s", "running" if self.ahu.running else "still stopped")
            elif topic == SCENARIO_TOPIC:
                self.start_scenario(payload)

    def start_scenario(self, payload):
        try:
            name = json.loads(payload)["scenario"]
            self.ahu.start_scenario(name)
            log.info("Scenario started: %s", name)
        except (ValueError, KeyError, TypeError) as error:
            log.warning("Invalid scenario message ignored: %r", error)

    def publish_sensors(self):
        for sensor in self.sensors:
            if sensor.is_due(self.elapsed):
                message = sensor.to_dict(self.ahu, config.SITE_ID, config.EQUIPMENT_ID, config.EQUIPMENT_TYPE)
                self.publish(f"sensors/{sensor.topic}", message)

    def publish_alarms(self):
        """Publish an alarm only when its state changes, retained for late subscribers."""
        for name, (attribute, severity, text) in ALARMS.items():
            active = getattr(self.ahu, attribute)
            if self.published_alarms.get(name) == active:
                continue
            self.published_alarms[name] = active
            self.publish(f"alarms/{name}", {
                "site_id": config.SITE_ID,
                "equipment_id": config.EQUIPMENT_ID,
                "timestamp": utc_timestamp(),
                "alarm_type": name,
                "severity": severity,
                "active": active,
                "message": text,
            }, qos=1, retain=True)

    def publish(self, subtopic, message, **options):
        self.client.publish(f"{config.BASE_TOPIC}/{subtopic}", json.dumps(message, ensure_ascii=False), **options)

    def tick(self):
        """One simulated second. Without a broker, the unit runs but nothing is sent."""
        self.handle_events()
        self.ahu.step(1)
        if self.client.is_connected():
            self.publish_sensors()
            self.publish_alarms()
        self.elapsed += 1


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    signal.signal(signal.SIGTERM, signal.default_int_handler)  # docker stop = Ctrl+C

    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    client.will_set(STATUS_TOPIC, "offline", qos=1, retain=True)
    now = time.localtime()
    ahu = AirHandlingUnit(config.OUTDOOR_AVERAGE, now.tm_hour * 3600 + now.tm_min * 60 + now.tm_sec)
    simulator = Simulator(client, ahu)

    # connect_async + loop_start: paho retries in the background until the broker answers
    client.reconnect_delay_set(min_delay=1, max_delay=30)
    client.connect_async(config.MQTT_HOST, config.MQTT_PORT)
    client.loop_start()
    log.info("Simulator started, broker %s:%s", config.MQTT_HOST, config.MQTT_PORT)

    try:
        while True:
            simulator.tick()
            time.sleep(1)
    except KeyboardInterrupt:
        log.info("Stopping")
        if client.is_connected():
            client.publish(STATUS_TOPIC, "offline", qos=1, retain=True).wait_for_publish(2)
        client.disconnect()
        client.loop_stop()


if __name__ == "__main__":
    main()
