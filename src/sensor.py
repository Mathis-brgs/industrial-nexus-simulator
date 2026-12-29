"""A sensor reads one value of the AHU model, adds noise and formats the message."""
import random
from datetime import datetime, timezone


def utc_timestamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Sensor:
    def __init__(self, sensor_id, topic, sensor_type, unit, location, attribute,
                 range_min, range_max, noise, interval_seconds, alarm=None):
        # Sensor identity
        self.sensor_id = sensor_id
        self.topic = topic
        self.sensor_type = sensor_type
        self.unit = unit
        self.location = location

        # Name of the AirHandlingUnit attribute measured by this sensor
        self.attribute = attribute

        # Measuring range: a real sensor cannot report anything outside it
        self.range_min = range_min
        self.range_max = range_max

        # Standard deviation of the measurement noise
        self.noise = noise

        # Publishing frequency
        self.interval_seconds = interval_seconds

        # Name of the AirHandlingUnit alarm linked to this sensor, if any
        self.alarm = alarm

    def is_due(self, elapsed_seconds):
        return elapsed_seconds % self.interval_seconds == 0

    def in_alarm(self, ahu):
        return self.alarm is not None and getattr(ahu, self.alarm)

    def read(self, ahu):
        value = getattr(ahu, self.attribute)
        # No noise on a true zero: a stopped fan or a closed valve reads 0
        if value != 0:
            value += random.gauss(0, self.noise)
        return round(max(self.range_min, min(self.range_max, value)), 2)

    def to_dict(self, ahu, site_id, equipment_id, equipment_type):
        return {
            "site_id": site_id,
            "equipment_id": equipment_id,
            "equipment_type": equipment_type,
            "timestamp": utc_timestamp(),
            "sensor_id": self.sensor_id,
            "sensor_type": self.sensor_type,
            "location": self.location,
            "value": self.read(ahu),
            "unit": self.unit,
            "status": "ALARM" if self.in_alarm(ahu) else "OK",
        }


def create_sensors():
    """The 12 sensors of the unit. Ranges are described in docs/cta_sensor_mapping.md."""
    return [
        Sensor("TEMP_SOUF_01", "temp_soufflage", "temperature", "°C", "soufflage", "temp_supply", -20, 60, 0.1, 5, alarm="frost_fault"),
        Sensor("TEMP_REP_01", "temp_reprise", "temperature", "°C", "reprise", "temp_return", -20, 60, 0.1, 5),
        Sensor("TEMP_EXT_01", "temp_exterieure", "temperature", "°C", "exterieur", "temp_outdoor", -20, 60, 0.1, 30),
        Sensor("HYGRO_SOUF_01", "hygro_soufflage", "humidity", "%HR", "soufflage", "humidity_supply", 0, 100, 0.5, 10),
        Sensor("HYGRO_REP_01", "hygro_reprise", "humidity", "%HR", "reprise", "humidity_return", 0, 100, 0.5, 10),
        Sensor("DP_G4_01", "dp_filtre_g4", "pressure", "Pa", "filtre_g4", "filter_drop_g4", 0, 500, 2, 30, alarm="filter_alarm"),
        Sensor("DP_F7_01", "dp_filtre_f7", "pressure", "Pa", "filtre_f7", "filter_drop_f7", 0, 500, 2, 30),
        Sensor("DEBIT_SOUF_01", "debit_soufflage", "airflow", "m³/h", "soufflage", "airflow", 0, 10000, 30, 10),
        Sensor("P_CHAUD_01", "puissance_chaud", "power", "kW", "batterie_chaude", "heating_power", 0, 150, 0.2, 10),
        Sensor("P_FROID_01", "puissance_froid", "power", "kW", "batterie_froide", "cooling_power", 0, 120, 0.2, 10),
        Sensor("VIT_MOT_01", "vitesse_moteur", "frequency", "Hz", "ventilateur", "fan_speed", 0, 55, 0.05, 10),
        Sensor("P_EG_01", "pression_eau_glacee", "pressure", "bar", "eau_glacee", "chilled_water_pressure", 0, 6, 0.02, 10),
    ]
