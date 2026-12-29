import json
from unittest.mock import MagicMock

from ahu import AirHandlingUnit
from main import RESET_TOPIC, SCENARIO_TOPIC, Simulator


def create_simulator():
    client = MagicMock()
    client.is_connected.return_value = True
    return Simulator(client, AirHandlingUnit())


def published(simulator, kind):
    calls = simulator.client.publish.call_args_list
    return [(c.args[0], json.loads(c.args[1])) for c in calls if f"/{kind}/" in c.args[0]]


def test_first_tick_publishes_the_twelve_sensors():
    simulator = create_simulator()
    simulator.tick()
    assert len(published(simulator, "sensors")) == 12


def test_nothing_is_published_without_a_broker():
    simulator = create_simulator()
    simulator.client.is_connected.return_value = False
    simulator.tick()
    simulator.client.publish.assert_not_called()


def test_frost_scenario_and_reset_through_mqtt():
    simulator = create_simulator()
    simulator.events.put((SCENARIO_TOPIC, b'{"scenario": "frost"}'))
    for _ in range(180):
        simulator.tick()
    simulator.events.put((SCENARIO_TOPIC, b'{"scenario": "normal"}'))
    for _ in range(600):
        simulator.tick()
    simulator.events.put((RESET_TOPIC, b""))
    simulator.tick()

    states = [m["active"] for topic, m in published(simulator, "alarms") if topic.endswith("antigel")]
    assert states == [False, True, False]  # one message per change, not one per second


def test_invalid_scenario_messages_are_ignored():
    simulator = create_simulator()
    for payload in (b"not json", b"[]", b"{}", b'{"scenario": "fire"}', b'{"scenario": []}', b"\xff"):
        simulator.events.put((SCENARIO_TOPIC, payload))
    simulator.tick()
    assert simulator.ahu.scenario == "normal"
