"""Settings, read from environment variables with defaults for local use."""
import os

MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))

SITE_ID = os.getenv("SITE_ID", "site_001")
EQUIPMENT_ID = os.getenv("EQUIPMENT_ID", "cta_001")
EQUIPMENT_TYPE = "AHU"

BASE_TOPIC = f"nexus/{SITE_ID}/{EQUIPMENT_ID}"

# Average outdoor temperature of the simulated day, in °C
OUTDOOR_AVERAGE = float(os.getenv("OUTDOOR_AVERAGE", "5"))
