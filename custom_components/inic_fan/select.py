from __future__ import annotations

from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_DEVICE_ID,
    CONF_DP_COUNTDOWN,
    CONF_DP_H_SWING,
    CONF_DP_V_SWING,
    COUNTDOWN_OPTIONS,
    DEFAULT_DP_COUNTDOWN,
    DEFAULT_DP_H_SWING,
    DEFAULT_DP_V_SWING,
    DOMAIN,
    H_SWING_OPTION_TO_RAW,
    H_SWING_OPTIONS,
    H_SWING_RAW_TO_OPTION,
    V_SWING_OPTION_TO_RAW,
    V_SWING_OPTIONS,
    V_SWING_RAW_TO_OPTION,
)
from .coordinator import InicFanCoordinator, async_get_coordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator, cfg = await async_get_coordinator(hass, entry)
    async_add_entities([
        InicFanSwingAngleSelect(coordinator, entry, cfg),
        InicFanVerticalSwingSelect(coordinator, entry, cfg),
        InicFanCountdownSelect(coordinator, entry, cfg),
    ])


class _InicFanBaseSelect(CoordinatorEntity, SelectEntity):
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: InicFanCoordinator,
        entry: ConfigEntry,
        cfg: dict,
    ) -> None:
        super().__init__(coordinator)
        self._cfg = cfg
        self._entry = entry
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, cfg[CONF_DEVICE_ID])},
            name=entry.title,
            manufacturer="iNIC",
            model="Smart Fan",
        )

    @property
    def _dps(self) -> dict:
        return self.coordinator.data or {}

    async def _async_set_dp(self, dp: int, value: Any) -> None:
        await self.hass.async_add_executor_job(self.coordinator.set_dp, dp, value)
        await self.coordinator.async_request_refresh()


class InicFanSwingAngleSelect(_InicFanBaseSelect):
    _attr_translation_key = "swing_angle"
    _attr_options = H_SWING_OPTIONS
    _attr_icon = "mdi:arrow-left-right"

    def __init__(
        self,
        coordinator: InicFanCoordinator,
        entry: ConfigEntry,
        cfg: dict,
    ) -> None:
        super().__init__(coordinator, entry, cfg)
        self._attr_unique_id = f"{entry.entry_id}_swing_angle"
        self._dp = cfg.get(CONF_DP_H_SWING, DEFAULT_DP_H_SWING)

    @property
    def current_option(self) -> str | None:
        val = self._dps.get(self._dp)
        if val is None:
            return None
        return H_SWING_RAW_TO_OPTION.get(str(val))

    async def async_select_option(self, option: str) -> None:
        raw = H_SWING_OPTION_TO_RAW.get(option)
        if raw is not None:
            await self._async_set_dp(self._dp, raw)


class InicFanVerticalSwingSelect(_InicFanBaseSelect):
    _attr_translation_key = "vertical_swing"
    _attr_options = V_SWING_OPTIONS
    _attr_icon = "mdi:arrow-up-down"

    def __init__(
        self,
        coordinator: InicFanCoordinator,
        entry: ConfigEntry,
        cfg: dict,
    ) -> None:
        super().__init__(coordinator, entry, cfg)
        self._attr_unique_id = f"{entry.entry_id}_vertical_swing"
        self._dp = cfg.get(CONF_DP_V_SWING, DEFAULT_DP_V_SWING)

    @property
    def current_option(self) -> str | None:
        val = self._dps.get(self._dp)
        if val is None:
            return None
        return V_SWING_RAW_TO_OPTION.get(str(val))

    async def async_select_option(self, option: str) -> None:
        raw = V_SWING_OPTION_TO_RAW.get(option)
        if raw is not None:
            await self._async_set_dp(self._dp, raw)


class InicFanCountdownSelect(_InicFanBaseSelect):
    _attr_translation_key = "countdown"
    _attr_options = COUNTDOWN_OPTIONS
    _attr_icon = "mdi:timer-outline"

    def __init__(
        self,
        coordinator: InicFanCoordinator,
        entry: ConfigEntry,
        cfg: dict,
    ) -> None:
        super().__init__(coordinator, entry, cfg)
        self._attr_unique_id = f"{entry.entry_id}_countdown"
        self._dp = cfg.get(CONF_DP_COUNTDOWN, DEFAULT_DP_COUNTDOWN)

    @property
    def current_option(self) -> str | None:
        val = self._dps.get(self._dp)
        if val is None:
            return None
        s = str(val)
        return s if s in COUNTDOWN_OPTIONS else None

    async def async_select_option(self, option: str) -> None:
        if option in COUNTDOWN_OPTIONS:
            await self._async_set_dp(self._dp, option)
