import random
from datetime import datetime, timezone

class Sensor:
    def __init__(self, sensor_id, sensor_type, unit, location, range_min, range_max, target, interval_seconds):
        # Sensor identity
        self.sensor_id = sensor_id
        self.sensor_type = sensor_type
        self.unit = unit
        self.location = location

        # Physical range
        self.range_min = range_min
        self.range_max = range_max

        # Setpoint
        self.target = target

        # Publishing frequency
        self.interval_seconds = interval_seconds

        # Current value
        self._current_value = target

    def tick(self):
        # Recall force
        recall = 0.1 * (self.target - self._current_value)

        # Gaussian noise
        noise = random.gauss(0, 0.3)

        # Update value
        self._current_value += recall + noise

        # Clamp within physical bounds
        self._current_value = max(self.range_min, min(self.range_max, self._current_value))
        
        return round(self._current_value, 2)

    def to_dict(self, site_id, equipment_id, equipment_type):
        return {
            "site_id": site_id,
            "equipment_id": equipment_id,
            "equipment_type": equipment_type,
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "sensor_id": self.sensor_id,
            "sensor_type": self.sensor_type,
            "value": self.tick(),
            "unit": self.unit,
            "status": "OK"
        }