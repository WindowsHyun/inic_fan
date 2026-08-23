from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_DEVICE_ID,
    CONF_DP_MEMORY,
    CONF_DP_MUTE,
    DEFAULT_DP_MEMORY,
    DEFAULT_DP_MUTE,
    DOMAIN,
)
from .coordinator import InicFanCoordinator, async_get_coordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator, cfg = await async_get_coordinator(hass, entry)
    async_add_entities([
        InicFanMuteSwitch(coordinator, entry, cfg),
        InicFanMemorySwitch(coordinator, entry, cfg),
    ])


class _InicFanBaseSwitch(CoordinatorEntity, SwitchEntity):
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

    @property
    def is_on(self) -> bool | None:
        val = self._dps.get(self._dp)
        return bool(val) if val is not None else None

    async def async_turn_on(self, **kwargs) -> None:
        await self._async_set_dp(True)

    async def async_turn_off(self, **kwargs) -> None:
        await self._async_set_dp(False)

    async def _async_set_dp(self, value: bool) -> None:
        await self.hass.async_add_executor_job(self.coordinator.set_dp, self._dp, value)
        await self.coordinator.async_request_refresh()


class InicFanMuteSwitch(_InicFanBaseSwitch):
    """mute DP (101): True = 무음(소리 끔), False = 소리 켬."""

    _attr_translation_key = "mute"
    _attr_icon = "mdi:volume-off"

    def __init__(
        self,
        coordinator: InicFanCoordinator,
        entry: ConfigEntry,
        cfg: dict,
    ) -> None:
        super().__init__(coordinator, entry, cfg)
        self._attr_unique_id = f"{entry.entry_id}_mute"
        self._dp = cfg.get(CONF_DP_MUTE, DEFAULT_DP_MUTE)


class InicFanMemorySwitch(_InicFanBaseSwitch):
    """memory_fun DP (102): True = 마지막 설정 기억."""

    _attr_translation_key = "memory_fun"
    _attr_icon = "mdi:content-save-cog"

    def __init__(
        self,
        coordinator: InicFanCoordinator,
        entry: ConfigEntry,
        cfg: dict,
    ) -> None:
        super().__init__(coordinator, entry, cfg)
        self._attr_unique_id = f"{entry.entry_id}_memory"
        self._dp = cfg.get(CONF_DP_MEMORY, DEFAULT_DP_MEMORY)
