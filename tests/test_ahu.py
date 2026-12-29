import pytest

from ahu import SUPPLY_SETPOINT, AirHandlingUnit, humidity_at


def run(ahu, seconds):
    for _ in range(seconds):
        ahu.step(1)
    return ahu


@pytest.mark.parametrize("outdoor", [-5, 5, 12, 32])
def test_supply_temperature_reaches_setpoint_in_any_season(outdoor):
    ahu = run(AirHandlingUnit(outdoor_average=outdoor), 3600)
    assert ahu.temp_supply == pytest.approx(SUPPLY_SETPOINT, abs=0.3)


def test_supply_temperature_recovers_after_a_disturbance():
    ahu = run(AirHandlingUnit(), 600)
    ahu.temp_supply = 14
    run(ahu, 900)
    assert ahu.temp_supply == pytest.approx(SUPPLY_SETPOINT, abs=0.3)


def test_winter_heats_and_summer_cools():
    winter = run(AirHandlingUnit(outdoor_average=-5), 3600)
    summer = run(AirHandlingUnit(outdoor_average=32), 3600)
    assert winter.heating_power > 0 and winter.cooling_power == 0
    assert summer.cooling_power > 0 and summer.heating_power == 0


def test_airflow_and_filter_drop_follow_fan_speed():
    slow, fast = AirHandlingUnit(), AirHandlingUnit()
    slow.fan_speed, fast.fan_speed = 20, 40
    assert fast.airflow == pytest.approx(2 * slow.airflow)
    assert fast.filter_drop_g4 == pytest.approx(4 * slow.filter_drop_g4)


def test_outdoor_temperature_is_warmer_in_the_afternoon():
    assert AirHandlingUnit(time_of_day=16 * 3600).temp_outdoor > AirHandlingUnit(time_of_day=4 * 3600).temp_outdoor


def test_heating_air_dries_it():
    assert humidity_at(80, temp_from=5, temp_to=19) < 40
    assert humidity_at(80, temp_from=30, temp_to=15) == 100
