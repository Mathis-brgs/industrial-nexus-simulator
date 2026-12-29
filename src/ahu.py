"""Simplified physical model of an air handling unit (AHU, "CTA" in French).

Air path: outdoor air -> G4 filter -> F7 filter -> heat recovery wheel -> fan
-> heating coil -> cooling coil -> supply air -> room -> return air.

Every value here is exact. Measurement noise is added by the Sensor class.
"""
import math

from pi_controller import PIController

# Control
SUPPLY_SETPOINT = 19.0  # °C
FAN_SPEED_SETPOINT = 35.0  # Hz
FAN_RAMP = 1.0  # Hz per second

# Equipment
FAN_NOMINAL_SPEED = 50.0  # Hz
FAN_NOMINAL_FLOW = 8000.0  # m³/h at nominal speed with clean filters
HEATING_COIL_MAX = 60.0  # kW
COOLING_COIL_MAX = 60.0  # kW
WHEEL_MAX_EFFICIENCY = 0.6
AIR_HEAT_CAPACITY = 0.34e-3  # kWh per m³ and per °C

# Pressure drop of a clean filter at the reference airflow
REFERENCE_FLOW = 5000.0  # m³/h
G4_CLEAN_DROP = 80.0  # Pa
F7_CLEAN_DROP = 120.0  # Pa

# Time constants, in seconds
SUPPLY_TIME_CONSTANT = 60.0
ROOM_TIME_CONSTANT = 1800.0
STOPPED_TIME_CONSTANT = 600.0

PLANT_ROOM_TEMP = 15.0  # °C, the unit drifts towards it when stopped
ROOM_HEAT_GAIN = 3.0  # °C added by people, lighting and equipment
OUTDOOR_HUMIDITY = 80.0  # %RH
OUTDOOR_DAILY_AMPLITUDE = 5.0  # °C around the daily average


def saturation_pressure(temp):
    """Saturation vapour pressure of water, in hPa (Magnus formula)."""
    return 6.112 * math.exp(17.62 * temp / (243.12 + temp))


def humidity_at(humidity, temp_from, temp_to):
    """Relative humidity of the same air once heated or cooled to temp_to."""
    result = humidity * saturation_pressure(temp_from) / saturation_pressure(temp_to)
    return min(100.0, result)


def approach(value, target, time_constant, dt):
    """First-order response: move value towards target."""
    return value + (target - value) * (1 - math.exp(-dt / time_constant))


class AirHandlingUnit:
    def __init__(self, outdoor_average=5.0, time_of_day=0.0):
        self.outdoor_average = outdoor_average
        self.time_of_day = time_of_day  # seconds since midnight

        self.controller = PIController(kp=3.0, ti=60.0)

        # Start in normal operation rather than from a cold, stopped unit
        self.fan_speed = FAN_SPEED_SETPOINT
        self.temp_supply = SUPPLY_SETPOINT
        self.temp_return = SUPPLY_SETPOINT + ROOM_HEAT_GAIN
        self.heating_power = 0.0
        self.cooling_power = 0.0
        self.chilled_water_pressure = 2.5

    @property
    def temp_outdoor(self):
        """Daily cycle: coldest at 4 am, warmest at 4 pm."""
        phase = 2 * math.pi * (self.time_of_day / 86400 - 10 / 24)
        return self.outdoor_average + OUTDOOR_DAILY_AMPLITUDE * math.sin(phase)

    @property
    def airflow(self):
        return FAN_NOMINAL_FLOW * self.fan_speed / FAN_NOMINAL_SPEED

    @property
    def filter_drop_g4(self):
        # The pressure drop grows with the square of the airflow
        return G4_CLEAN_DROP * (self.airflow / REFERENCE_FLOW) ** 2

    @property
    def filter_drop_f7(self):
        return F7_CLEAN_DROP * (self.airflow / REFERENCE_FLOW) ** 2

    @property
    def humidity_supply(self):
        return humidity_at(OUTDOOR_HUMIDITY, self.temp_outdoor, self.temp_supply)

    @property
    def humidity_return(self):
        # The room is warmer than the supply air, and people add some moisture
        return min(100.0, humidity_at(self.humidity_supply, self.temp_supply, self.temp_return) + 5)

    def wheel_efficiency(self):
        """Recover just enough heat to reach the setpoint, never more."""
        gap = self.temp_return - self.temp_outdoor
        if gap <= 0:  # hotter outside than inside: the wheel pre-cools the air
            return WHEEL_MAX_EFFICIENCY
        needed = (SUPPLY_SETPOINT - self.temp_outdoor) / gap
        return max(0.0, min(WHEEL_MAX_EFFICIENCY, needed))

    def step(self, dt=1.0):
        """Advance the simulation by dt seconds."""
        self.time_of_day = (self.time_of_day + dt) % 86400
        self._update_fan(dt)
        self._update_coils(dt)
        self._update_temperatures(dt)

    def _update_fan(self, dt):
        gap = FAN_SPEED_SETPOINT - self.fan_speed
        self.fan_speed += max(-FAN_RAMP * dt, min(FAN_RAMP * dt, gap))

    def _update_coils(self, dt):
        # One controller, two valves: positive output heats, negative cools
        output = self.controller.update(SUPPLY_SETPOINT, self.temp_supply, dt)
        self.heating_power = HEATING_COIL_MAX * max(0.0, output) / 100
        self.cooling_power = COOLING_COIL_MAX * max(0.0, -output) / 100
        self.chilled_water_pressure = 2.5 - 0.5 * self.cooling_power / COOLING_COIL_MAX

    def _update_temperatures(self, dt):
        after_wheel = self.temp_outdoor + self.wheel_efficiency() * (self.temp_return - self.temp_outdoor)
        coil_effect = (self.heating_power - self.cooling_power) / (AIR_HEAT_CAPACITY * self.airflow)
        self.temp_supply = approach(self.temp_supply, after_wheel + coil_effect, SUPPLY_TIME_CONSTANT, dt)
        self.temp_return = approach(self.temp_return, self.temp_supply + ROOM_HEAT_GAIN, ROOM_TIME_CONSTANT, dt)
