from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback

from .const import (
    CONF_DEVICE_ID,
    CONF_DP_CHILD_LOCK,
    CONF_DP_COUNTDOWN,
    CONF_DP_H_SWING,
    CONF_DP_MEMORY,
    CONF_DP_MODE,
    CONF_DP_MUTE,
    CONF_DP_SPEED,
    CONF_DP_SWITCH,
    CONF_DP_V_SWING,
    CONF_HOST,
    CONF_LOCAL_KEY,
    CONF_PROTOCOL_VERSION,
    CONF_SPEED_COUNT,
    DEFAULT_DP_CHILD_LOCK,
    DEFAULT_DP_COUNTDOWN,
    DEFAULT_DP_H_SWING,
    DEFAULT_DP_MEMORY,
    DEFAULT_DP_MODE,
    DEFAULT_DP_MUTE,
    DEFAULT_DP_SPEED,
    DEFAULT_DP_SWITCH,
    DEFAULT_DP_V_SWING,
    DEFAULT_PROTOCOL_VERSION,
    DEFAULT_SPEED_COUNT,
    DOMAIN,
)


class InicFanConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            data = {
                CONF_DEVICE_ID: (user_input.get(CONF_DEVICE_ID) or "").strip(),
                CONF_LOCAL_KEY: (user_input.get(CONF_LOCAL_KEY) or "").strip(),
                CONF_HOST: (user_input.get(CONF_HOST) or "").strip(),
                CONF_SPEED_COUNT: user_input.get(CONF_SPEED_COUNT, DEFAULT_SPEED_COUNT),
                CONF_PROTOCOL_VERSION: user_input.get(
                    CONF_PROTOCOL_VERSION, DEFAULT_PROTOCOL_VERSION
                ),
            }

            if not data[CONF_DEVICE_ID]:
                errors[CONF_DEVICE_ID] = "required"
            if not data[CONF_LOCAL_KEY]:
                errors[CONF_LOCAL_KEY] = "required"
            if not data[CONF_HOST]:
                errors[CONF_HOST] = "required"

            if not errors:
                name = user_input.get("name", "iNIC Fan").strip() or "iNIC Fan"
                return self.async_create_entry(title=name, data=data)

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_DEVICE_ID): str,
                    vol.Required(CONF_LOCAL_KEY): str,
                    vol.Required(CONF_HOST, default="192.168.0.64"): str,
                    vol.Optional("name", default="iNIC Fan"): str,
                    vol.Optional(CONF_SPEED_COUNT, default=DEFAULT_SPEED_COUNT): vol.All(
                        int, vol.Range(min=1, max=16)
                    ),
                    vol.Optional(
                        CONF_PROTOCOL_VERSION, default=DEFAULT_PROTOCOL_VERSION
                    ): vol.In([3.1, 3.3, 3.4, 3.5]),
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return InicFanOptionsFlow(config_entry)


class InicFanOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry) -> None:
        self._entry = config_entry

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        d = {**self._entry.data, **self._entry.options}
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_DP_SWITCH, default=d.get(CONF_DP_SWITCH, DEFAULT_DP_SWITCH)
                    ): int,
                    vol.Optional(
                        CONF_DP_MODE, default=d.get(CONF_DP_MODE, DEFAULT_DP_MODE)
                    ): int,
                    vol.Optional(
                        CONF_DP_SPEED, default=d.get(CONF_DP_SPEED, DEFAULT_DP_SPEED)
                    ): int,
                    vol.Optional(
                        CONF_DP_H_SWING, default=d.get(CONF_DP_H_SWING, DEFAULT_DP_H_SWING)
                    ): int,
                    vol.Optional(
                        CONF_DP_V_SWING, default=d.get(CONF_DP_V_SWING, DEFAULT_DP_V_SWING)
                    ): int,
                    vol.Optional(
                        CONF_DP_COUNTDOWN,
                        default=d.get(CONF_DP_COUNTDOWN, DEFAULT_DP_COUNTDOWN),
                    ): int,
                    vol.Optional(
                        CONF_DP_CHILD_LOCK,
                        default=d.get(CONF_DP_CHILD_LOCK, DEFAULT_DP_CHILD_LOCK),
                    ): int,
                    vol.Optional(
                        CONF_DP_MUTE,
                        default=d.get(CONF_DP_MUTE, DEFAULT_DP_MUTE),
                    ): int,
                    vol.Optional(
                        CONF_DP_MEMORY,
                        default=d.get(CONF_DP_MEMORY, DEFAULT_DP_MEMORY),
                    ): int,
                }
            ),
        )
