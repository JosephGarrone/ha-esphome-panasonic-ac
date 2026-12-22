"""Set the device hostname (and optionally its friendly name) at run time, from the web UI or Home Assistant.

The name is stored in flash and applied at boot, before Wi-Fi, mDNS and the API start. Changing it reboots the
device after a second.
"""

import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import text
from esphome.const import CONF_ID, ENTITY_CATEGORY_CONFIG

CODEOWNERS = ["@JosephGarrone"]
AUTO_LOAD = ["text"]

CONF_HOSTNAME = "hostname"
CONF_FRIENDLY_NAME = "friendly_name"

# RFC 1123 label, lower case; 31 characters leaves room for "-xxxxxx" (name_add_mac_suffix) within the 63 limit
HOSTNAME_PATTERN = "^[a-z0-9]([a-z0-9-]{0,29}[a-z0-9])?$"
HOSTNAME_MAX = 31
FRIENDLY_NAME_MAX = 63

runtime_name_ns = cg.esphome_ns.namespace("runtime_name")
RuntimeName = runtime_name_ns.class_("RuntimeName", cg.Component)
RuntimeNameText = runtime_name_ns.class_("RuntimeNameText", text.Text)

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(RuntimeName),
        cv.Optional(CONF_HOSTNAME): text.text_schema(
            RuntimeNameText, icon="mdi:dns", entity_category=ENTITY_CATEGORY_CONFIG, mode="TEXT"
        ),
        cv.Optional(CONF_FRIENDLY_NAME): text.text_schema(
            RuntimeNameText, icon="mdi:rename", entity_category=ENTITY_CATEGORY_CONFIG, mode="TEXT"
        ),
    }
).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)

    if conf := config.get(CONF_HOSTNAME):
        t = await text.new_text(conf, var, False, min_length=1, max_length=HOSTNAME_MAX, pattern=HOSTNAME_PATTERN)
        cg.add(var.set_hostname_text(t))

    if conf := config.get(CONF_FRIENDLY_NAME):
        t = await text.new_text(conf, var, True, min_length=1, max_length=FRIENDLY_NAME_MAX)
        cg.add(var.set_friendly_name_text(t))
