import pytest

from ahu import AirHandlingUnit


def run(ahu, seconds):
    for _ in range(seconds):
        ahu.step(1)


def tripped_ahu():
    ahu = AirHandlingUnit()
    ahu.start_scenario("frost")
    run(ahu, 180)
    assert ahu.frost_fault
    return ahu


def test_no_alarm_in_normal_operation():
    ahu = AirHandlingUnit()
    run(ahu, 3600)
    assert ahu.running and not ahu.filter_alarm


def test_clogged_filter_raises_alarm_without_stopping_the_unit():
    ahu = AirHandlingUnit()
    clean_airflow = ahu.airflow
    ahu.start_scenario("filter_clogging")
    run(ahu, 180)
    assert ahu.filter_alarm and ahu.running
    assert ahu.airflow < clean_airflow

    ahu.start_scenario("normal")  # filter replaced
    assert not ahu.filter_alarm


def test_frost_stops_the_unit():
    ahu = tripped_ahu()
    run(ahu, 60)
    assert ahu.airflow == 0 and ahu.heating_power == 0


def test_frost_fault_stays_latched_until_reset():
    ahu = tripped_ahu()
    ahu.start_scenario("normal")
    run(ahu, 600)
    assert not ahu.running

    ahu.reset_fault()
    run(ahu, 1800)
    assert ahu.running
    assert ahu.temp_supply == pytest.approx(19, abs=0.3)


def test_reset_is_refused_while_it_is_still_too_cold():
    ahu = tripped_ahu()
    ahu.temp_supply = 4
    ahu.reset_fault()
    assert ahu.frost_fault


def test_fault_trips_again_if_the_cause_is_not_repaired():
    ahu = tripped_ahu()
    run(ahu, 600)
    ahu.reset_fault()
    assert ahu.running
    run(ahu, 300)
    assert ahu.frost_fault


def test_unknown_scenario_is_rejected():
    with pytest.raises(ValueError):
        AirHandlingUnit().start_scenario("fire")
