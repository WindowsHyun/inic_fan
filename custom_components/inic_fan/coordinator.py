from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_DEVICE_ID,
    CONF_HOST,
    CONF_LOCAL_KEY,
    CONF_PROTOCOL_VERSION,
    DEFAULT_PROTOCOL_VERSION,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)


class InicFanCoordinator(DataUpdateCoordinator):
    def __init__(self, hass: HomeAssistant, cfg: dict) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self._cfg = cfg

    def _get_device(self):
        import tinytuya

        device = tinytuya.Device(
            dev_id=self._cfg[CONF_DEVICE_ID],
            address=self._cfg[CONF_HOST],
            local_key=self._cfg[CONF_LOCAL_KEY],
            version=self._cfg.get(CONF_PROTOCOL_VERSION, DEFAULT_PROTOCOL_VERSION),
        )
        device.set_socketTimeout(5)
        return device

    async def _async_update_data(self) -> dict:
        try:
            return await self.hass.async_add_executor_job(self._fetch_status)
        except Exception as err:
            raise UpdateFailed(f"Device unreachable: {err}") from err

    def _fetch_status(self) -> dict:
        device = self._get_device()
        status = device.status()
        if "Error" in status:
            raise ConnectionError(status["Error"])
        raw_dps = status.get("dps", {})
        dps = {}
        for k, v in raw_dps.items():
            dps[k] = v
            try:
                dps[int(k)] = v
            except (ValueError, TypeError):
                pass
        return dps

    def set_dp(self, dp: int, value: Any) -> None:
        device = self._get_device()
        if hasattr(device, "set_dp"):
            device.set_dp(value, dp)
            return
        device.set_value(dp, value)


async def async_get_coordinator(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> tuple[InicFanCoordinator, dict]:
    cfg = {**entry.data, **entry.options}
    domain_data = hass.data.setdefault(DOMAIN, {})
    coordinator = domain_data.get(entry.entry_id)
    if coordinator is None:
        coordinator = InicFanCoordinator(hass, cfg)
        await coordinator.async_config_entry_first_refresh()
        domain_data[entry.entry_id] = coordinator
    return coordinator, cfg
