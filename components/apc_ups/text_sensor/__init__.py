import esphome.codegen as cg
from esphome.components import text_sensor
import esphome.config_validation as cv
from esphome.const import CONF_STATUS

from .. import APC_UPS_COMPONENT_SCHEMA, CONF_APC_UPS_ID

try:
    from esphome.components.const import CONF_SERIAL_NUMBER
except ImportError:  # ESPHome < 2026.11.0
    CONF_SERIAL_NUMBER = "serial_number"

DEPENDENCIES = ["uart"]
CODEOWNERS = ["@syssi"]

CONF_CAUSE_OF_LAST_TRANSFER = "cause_of_last_transfer"
CONF_PROTOCOL_INFO = "protocol_info"
CONF_FIRMWARE_REVISION = "firmware_revision"
CONF_MANUFACTURE_DATE = "manufacture_date"
CONF_LAST_BATTERY_CHANGE_DATE = "last_battery_change_date"
CONF_LOCAL_IDENTIFIER = "local_identifier"
CONF_OLD_FIRMWARE_VERSION = "old_firmware_version"
CONF_MEASURE_UPC_FIRMWARE = "measure_upc_firmware"
CONF_COPYRIGHT_NOTICE = "copyright_notice"
CONF_SELF_TEST_RESULTS = "self_test_results"
CONF_ALARM_DELAY = "alarm_delay"
CONF_LINE_QUALITY = "line_quality"
CONF_MODEL_NAME = "model_name"

ICON_ALARM_DELAY = "mdi:bell-ring"
ICON_CAUSE_OF_LAST_TRANSFER = "mdi:transmission-tower"
ICON_COPYRIGHT_NOTICE = "mdi:copyright"
ICON_DATE = "mdi:calendar"
ICON_FIRMWARE = "mdi:numeric"
ICON_LINE_QUALITY = "mdi:sine-wave"
ICON_LOCAL_IDENTIFIER = "mdi:tag"
ICON_MODEL_NAME = "mdi:chip"
ICON_PROTOCOL_INFO = "mdi:protocol"
ICON_SELF_TEST_RESULTS = "mdi:clipboard-check"
ICON_SERIAL_NUMBER = "mdi:identifier"
ICON_STATUS = "mdi:heart-pulse"

TYPES = {
    CONF_STATUS: {"icon": ICON_STATUS},
    CONF_CAUSE_OF_LAST_TRANSFER: {"icon": ICON_CAUSE_OF_LAST_TRANSFER},
    CONF_PROTOCOL_INFO: {"icon": ICON_PROTOCOL_INFO},
    CONF_FIRMWARE_REVISION: {"icon": ICON_FIRMWARE},
    CONF_MANUFACTURE_DATE: {"icon": ICON_DATE},
    CONF_LAST_BATTERY_CHANGE_DATE: {"icon": ICON_DATE},
    CONF_LOCAL_IDENTIFIER: {"icon": ICON_LOCAL_IDENTIFIER},
    CONF_SERIAL_NUMBER: {"icon": ICON_SERIAL_NUMBER},
    CONF_OLD_FIRMWARE_VERSION: {"icon": ICON_FIRMWARE},
    CONF_MEASURE_UPC_FIRMWARE: {"icon": ICON_FIRMWARE},
    CONF_COPYRIGHT_NOTICE: {"icon": ICON_COPYRIGHT_NOTICE},
    CONF_SELF_TEST_RESULTS: {"icon": ICON_SELF_TEST_RESULTS},
    CONF_ALARM_DELAY: {"icon": ICON_ALARM_DELAY},
    CONF_LINE_QUALITY: {"icon": ICON_LINE_QUALITY},
    CONF_MODEL_NAME: {"icon": ICON_MODEL_NAME},
}

CONFIG_SCHEMA = APC_UPS_COMPONENT_SCHEMA.extend(
    {
        cv.Optional(type): text_sensor.text_sensor_schema(**kwargs)
        for type, kwargs in TYPES.items()
    }
)


async def to_code(config):
    paren = await cg.get_variable(config[CONF_APC_UPS_ID])

    for type in TYPES:
        if type in config:
            conf = config[type]
            var = await text_sensor.new_text_sensor(conf)
            cg.add(getattr(paren, f"set_{type}")(var))
