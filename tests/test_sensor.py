from datetime import datetime, timedelta, timezone

from ahu import AirHandlingUnit
from sensor import create_sensors


def test_twelve_sensors_with_unique_ids_and_topics():
    sensors = create_sensors()
    assert len(sensors) == 12
    assert len({s.sensor_id for s in sensors}) == 12
    assert len({s.topic for s in sensors}) == 12


def test_values_stay_in_measuring_range():
    ahu = AirHandlingUnit()
    for _ in range(600):
        ahu.step(1)
        for sensor in create_sensors():
            assert sensor.range_min <= sensor.read(ahu) <= sensor.range_max


def test_each_sensor_has_its_own_interval():
    sensor = next(s for s in create_sensors() if s.sensor_id == "TEMP_EXT_01")
    assert [t for t in range(61) if sensor.is_due(t)] == [0, 30, 60]


def test_timestamp_is_utc():
    message = create_sensors()[0].to_dict(AirHandlingUnit(), "site", "cta", "AHU")
    sent = datetime.strptime(message["timestamp"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    assert abs(datetime.now(timezone.utc) - sent) < timedelta(seconds=5)
