from pi_controller import PIController


def test_heats_when_too_cold_and_cools_when_too_hot():
    assert PIController(3, 60).update(setpoint=19, measure=15, dt=1) > 0
    assert PIController(3, 60).update(setpoint=19, measure=23, dt=1) < 0


def test_integral_increases_output_while_error_remains():
    controller = PIController(3, 60)
    first = controller.update(19, 18, 1)
    for _ in range(30):
        last = controller.update(19, 18, 1)
    assert last > first


def test_output_is_limited():
    assert PIController(3, 60).update(setpoint=200, measure=0, dt=1) == 100


def test_anti_windup_reacts_immediately_after_saturation():
    controller = PIController(3, 60)
    for _ in range(3600):
        controller.update(setpoint=100, measure=0, dt=1)
    # One hour of saturation must not keep the heating on once it is too hot
    assert controller.update(setpoint=19, measure=20, dt=1) < 0
