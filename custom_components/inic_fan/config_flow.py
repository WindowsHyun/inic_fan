from __future__ import annotations

import logging
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback

from .cloud import InicCloud, InicCloudError

_LOGGER = logging.getLogger(__name__)
from .const import (
    CONF_COUNTRY_CODE,
    CONF_DP_CHILD_LOCK,
    CONF_DP_H_SWING,
    CONF_DP_MODE,
    CONF_DP_SPEED,
    CONF_DP_SWITCH,
    CONF_DP_V_SWING,
    CONF_EMAIL,
    CONF_HOST,
    CONF_LOCAL_KEY,
    CONF_DEVICE_ID,
    CONF_PASSWORD,
    CONF_PROTOCOL_VERSION,
    CONF_REGION,
    CONF_SPEED_COUNT,
    DEFAULT_COUNTRY_CODE,
    DEFAULT_DP_CHILD_LOCK,
    DEFAULT_DP_H_SWING,
    DEFAULT_DP_MODE,
    DEFAULT_DP_SPEED,
    DEFAULT_DP_SWITCH,
    DEFAULT_DP_V_SWING,
    DEFAULT_PROTOCOL_VERSION,
    DEFAULT_REGION,
    DEFAULT_SPEED_COUNT,
    DOMAIN,
    REGIONS,
)


def _scan_lan(device_ids: list[str]) -> dict[str, str]:
    """UDP broadcast scan → {device_id: lan_ip}. Returns {} on any error."""
    try:
        import tinytuya
        found = tinytuya.deviceScan(verbose=False, maxretry=5, color=False)
        return {
            info["gwId"]: ip
            for ip, info in found.items()
            if info.get("gwId") in device_ids
        }
    except Exception:
        return {}


class InicFanConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._cloud: InicCloud | None = None
        self._devices: list[dict] = []
        self._discovered_ips: dict[str, str] = {}
        self._data: dict = {}

    # ------------------------------------------------------------------
    # Step 1: region + email + password
    # ------------------------------------------------------------------
    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            region = user_input[CONF_REGION]
            cloud = InicCloud(region=region)
            try:
                await self.hass.async_add_executor_job(
                    cloud.login,
                    user_input[CONF_EMAIL],
                    user_input[CONF_PASSWORD],
                    user_input.get(CONF_COUNTRY_CODE, DEFAULT_COUNTRY_CODE),
                )
                devices = await self.hass.async_add_executor_job(cloud.get_devices)
            except InicCloudError as err:
                _LOGGER.error("iNIC cloud auth error: %s", err)
                errors["base"] = "invalid_auth"
            except Exception as err:
                _LOGGER.error("iNIC connection error: %s", err)
                errors["base"] = "cannot_connect"
            else:
                if not devices:
                    return self.async_abort(reason="no_devices")
                # LAN scan to discover current IPs (fallback: cloud API ip field)
                device_ids = [d["id"] for d in devices]
                lan_ips = await self.hass.async_add_executor_job(_scan_lan, device_ids)
                for dev in devices:
                    dev["_host"] = lan_ips.get(dev["id"]) or dev.get("ip", "")
                self._cloud = cloud
                self._devices = devices
                self._data.update(user_input)
                return await self.async_step_device()

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_REGION, default=DEFAULT_REGION): vol.In(REGIONS),
                    vol.Required(CONF_EMAIL): str,
                    vol.Required(CONF_PASSWORD): str,
                    vol.Optional(CONF_COUNTRY_CODE, default=DEFAULT_COUNTRY_CODE): str,
                }
            ),
            errors=errors,
        )

    # ------------------------------------------------------------------
    # Step 2: pick device + confirm/override IP
    # ------------------------------------------------------------------
    async def async_step_device(self, user_input=None):
        errors = {}

        if user_input is not None:
            dev_id = user_input[CONF_DEVICE_ID]
            device = next((d for d in self._devices if d["id"] == dev_id), None)
            if device is None:
                return self.async_abort(reason="device_not_found")

            # Prefer form input; fall back to auto-discovered IP
            host = (user_input.get(CONF_HOST) or "").strip() or device.get("_host", "")
            if not host:
                errors["base"] = "ip_required"
            else:
                self._data.update(
                    {
                        CONF_DEVICE_ID: device["id"],
                        CONF_LOCAL_KEY: device.get("local_key", ""),
                        CONF_HOST: host,
                        CONF_SPEED_COUNT: user_input.get(CONF_SPEED_COUNT, DEFAULT_SPEED_COUNT),
                        CONF_PROTOCOL_VERSION: user_input.get(
                            CONF_PROTOCOL_VERSION, DEFAULT_PROTOCOL_VERSION
                        ),
                    }
                )
                name = device.get("name", "iNIC Fan")
                return self.async_create_entry(title=name, data=self._data)

        auto_count = sum(1 for d in self._devices if d.get("_host"))
        device_options = {
            d["id"]: "{} {}".format(
                d.get("name", d["id"]),
                "(IP: {})".format(d["_host"]) if d.get("_host") else "(IP 필요)",
            )
            for d in self._devices
        }

        return self.async_show_form(
            step_id="device",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_DEVICE_ID): vol.In(device_options),
                    vol.Optional(CONF_HOST, default=""): str,
                    vol.Optional(
                        CONF_SPEED_COUNT, default=DEFAULT_SPEED_COUNT
                    ): vol.All(int, vol.Range(min=1, max=16)),
                    vol.Optional(
                        CONF_PROTOCOL_VERSION, default=DEFAULT_PROTOCOL_VERSION
                    ): vol.In([3.1, 3.3, 3.4]),
                }
            ),
            description_placeholders={
                "device_count": str(len(self._devices)),
                "auto_count": str(auto_count),
            },
            errors=errors,
        )

    # ------------------------------------------------------------------
    # Options flow: tune DPs without re-auth
    # ------------------------------------------------------------------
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
                        CONF_DP_CHILD_LOCK,
                        default=d.get(CONF_DP_CHILD_LOCK, DEFAULT_DP_CHILD_LOCK),
                    ): int,
                }
            ),
        )
