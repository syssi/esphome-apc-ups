import esphome.codegen as cg
from esphome.components import binary_sensor
import esphome.config_validation as cv
from esphome.const import DEVICE_CLASS_CONNECTIVITY, ENTITY_CATEGORY_DIAGNOSTIC

from .. import APC_UPS_COMPONENT_SCHEMA, CONF_APC_UPS_ID

DEPENDENCIES = ["uart"]
CODEOWNERS = ["@syssi"]

CONF_FAULTS_PRESENT = "faults_present"

CONF_ONLINE_STATUS = "online_status"
CONF_SMART_MODE = "smart_mode"
CONF_RUNTIME_CALIBRATION = "runtime_calibration"
CONF_SMART_TRIM = "smart_trim"
CONF_SMART_BOOST = "smart_boost"
CONF_ON_LINE = "on_line"
CONF_ON_BATTERY = "on_battery"
CONF_OUTPUT_OVERLOADED = "output_overloaded"
CONF_BATTERY_LOW = "battery_low"
CONF_REPLACE_BATTERY = "replace_battery"

ICON_BATTERY_LOW = "mdi:battery-alert"
ICON_ON_BATTERY = "mdi:battery-arrow-down"
ICON_ON_LINE = "mdi:power-plug"
ICON_OUTPUT_OVERLOADED = "mdi:alert"
ICON_REPLACE_BATTERY = "mdi:battery-sync"
ICON_RUNTIME_CALIBRATION = "mdi:battery-clock"
ICON_SMART_BOOST = "mdi:chevron-double-up"
ICON_SMART_MODE = "mdi:cog"
ICON_SMART_TRIM = "mdi:chevron-double-down"

TYPES = {
    CONF_ONLINE_STATUS: {
        "device_class": DEVICE_CLASS_CONNECTIVITY,
        "entity_category": ENTITY_CATEGORY_DIAGNOSTIC,
    },
    CONF_SMART_MODE: {"icon": ICON_SMART_MODE},
    CONF_RUNTIME_CALIBRATION: {"icon": ICON_RUNTIME_CALIBRATION},
    CONF_SMART_TRIM: {"icon": ICON_SMART_TRIM},
    CONF_SMART_BOOST: {"icon": ICON_SMART_BOOST},
    CONF_ON_LINE: {"icon": ICON_ON_LINE},
    CONF_ON_BATTERY: {"icon": ICON_ON_BATTERY},
    CONF_OUTPUT_OVERLOADED: {"icon": ICON_OUTPUT_OVERLOADED},
    CONF_BATTERY_LOW: {"icon": ICON_BATTERY_LOW},
    CONF_REPLACE_BATTERY: {"icon": ICON_REPLACE_BATTERY},
}

CONFIG_SCHEMA = APC_UPS_COMPONENT_SCHEMA.extend(
    {
        cv.Optional(type): binary_sensor.binary_sensor_schema(**kwargs)
        for type, kwargs in TYPES.items()
    }
)


async def to_code(config):
    paren = await cg.get_variable(config[CONF_APC_UPS_ID])
    for type in TYPES:
        if type in config:
            conf = config[type]
            var = await binary_sensor.new_binary_sensor(conf)
            cg.add(getattr(paren, f"set_{type}")(var))
