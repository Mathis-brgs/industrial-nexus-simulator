"""Proportional-integral controller, as found in an air handling unit PLC."""


class PIController:
    """Output in %, from -100 (full cooling) to +100 (full heating)."""

    def __init__(self, kp, ti, output_min=-100.0, output_max=100.0):
        self.kp = kp  # proportional gain, in % per °C
        self.ti = ti  # integral time, in seconds
        self.output_min = output_min
        self.output_max = output_max
        self._integral = 0.0

    def update(self, setpoint, measure, dt):
        error = setpoint - measure
        integral = self._integral + self.kp * error * dt / self.ti
        output = self.kp * error + integral

        # Anti-windup: freeze the integral while the output is saturated,
        # otherwise it keeps growing and causes a large overshoot afterwards.
        if self.output_min <= output <= self.output_max:
            self._integral = integral

        return max(self.output_min, min(self.output_max, output))

    def reset(self):
        self._integral = 0.0
