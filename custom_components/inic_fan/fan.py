from __future__ import annotations

import math
from typing import Any

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_DEVICE_ID,
    CONF_DP_CHILD_LOCK,
    CONF_DP_COUNTDOWN,
    CONF_DP_H_SWING,
    CONF_DP_MODE,
    CONF_DP_SPEED,
    CONF_DP_SWITCH,
    CONF_DP_V_SWING,
    CONF_SPEED_COUNT,
    DEFAULT_DP_CHILD_LOCK,
    DEFAULT_DP_COUNTDOWN,
    DEFAULT_DP_H_SWING,
    DEFAULT_DP_MODE,
    DEFAULT_DP_SPEED,
    DEFAULT_DP_SWITCH,
    DEFAULT_DP_V_SWING,
    DEFAULT_SPEED_COUNT,
    DOMAIN,
    PRESET_3D,
    PRESET_AUTO,
    PRESET_MODES,
    PRESET_NATURAL,
    PRESET_NORMAL,
    PRESET_SLEEP,
)
from .coordinator import InicFanCoordinator, async_get_coordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator, cfg = await async_get_coordinator(hass, entry)
    async_add_entities([InicFanEntity(coordinator, entry, cfg)])


class InicFanEntity(CoordinatorEntity, FanEntity):
    _attr_has_entity_name = True
    _attr_name = None

    def __init__(
        self,
        coordinator: InicFanCoordinator,
        entry: ConfigEntry,
        cfg: dict,
    ) -> None:
        super().__init__(coordinator)
        self._cfg = cfg
        self._entry = entry
        self._attr_unique_id = entry.entry_id

        self._dp_switch = cfg.get(CONF_DP_SWITCH, DEFAULT_DP_SWITCH)
        self._dp_mode = cfg.get(CONF_DP_MODE, DEFAULT_DP_MODE)
        self._dp_speed = cfg.get(CONF_DP_SPEED, DEFAULT_DP_SPEED)
        self._dp_h_swing = cfg.get(CONF_DP_H_SWING, DEFAULT_DP_H_SWING)
        self._dp_v_swing = cfg.get(CONF_DP_V_SWING, DEFAULT_DP_V_SWING)
        self._dp_countdown = cfg.get(CONF_DP_COUNTDOWN, DEFAULT_DP_COUNTDOWN)
        self._dp_child_lock = cfg.get(CONF_DP_CHILD_LOCK, DEFAULT_DP_CHILD_LOCK)
        self._speed_count = cfg.get(CONF_SPEED_COUNT, DEFAULT_SPEED_COUNT)

        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, cfg[CONF_DEVICE_ID])},
            name=entry.title,
            manufacturer="iNIC",
            model="Smart Fan",
        )

    @property
    def supported_features(self) -> FanEntityFeature:
        return (
            FanEntityFeature.SET_SPEED
            | FanEntityFeature.PRESET_MODE
            | FanEntityFeature.OSCILLATE
            | FanEntityFeature.TURN_ON
            | FanEntityFeature.TURN_OFF
        )

    @property
    def preset_modes(self) -> list[str]:
        return PRESET_MODES

    @property
    def _dps(self) -> dict:
        return self.coordinator.data or {}

    @property
    def is_on(self) -> bool | None:
        return bool(self._dps.get(self._dp_switch))

    @property
    def percentage(self) -> int | None:
        raw = self._dps.get(self._dp_speed)
        if raw is None:
            return None
        level = _parse_speed_level(raw)
        return round(level / self._speed_count * 100)

    @property
    def speed_count(self) -> int:
        return self._speed_count

    @property
    def preset_mode(self) -> str | None:
        raw = self._dps.get(self._dp_mode)
        if raw is None:
            return None
        mapping = {
            "normal": PRESET_NORMAL,
            "nature": PRESET_NATURAL,
            "sleep": PRESET_SLEEP,
            "auto": PRESET_AUTO,
            "3Dmode": PRESET_3D,
        }
        return mapping.get(str(raw), str(raw))

    @property
    def oscillating(self) -> bool | None:
        val = self._dps.get(self._dp_h_swing)
        if isinstance(val, bool):
            return val
        if val is None:
            return None
        return str(val) not in {"Cancel", "cancel", "false", "off", "0"}

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "swing_angle": self._dps.get(self._dp_h_swing),
            "countdown": self._dps.get(self._dp_countdown),
            "v_swing": self._dps.get(self._dp_v_swing),
            "child_lock": self._dps.get(self._dp_child_lock),
            "vertical_swing": self._dps.get(self._dp_v_swing),
            "motion_status": self._dps.get(self._dp_v_swing),
            "mute": self._dps.get(101),
            "memory_fun": self._dps.get(102),
        }

    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
        **kwargs: Any,
    ) -> None:
        await self._async_set_dp(self._dp_switch, True)
        if percentage is not None:
            await self.async_set_percentage(percentage)
        if preset_mode is not None:
            await self.async_set_preset_mode(preset_mode)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._async_set_dp(self._dp_switch, False)

    async def async_set_percentage(self, percentage: int) -> None:
        level = max(1, min(self._speed_count, math.ceil(percentage / 100 * self._speed_count)))
        value = _format_speed_value(level, self._dps.get(self._dp_speed))
        await self._async_set_dp(self._dp_speed, value)

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        mapping = {
            PRESET_NORMAL: "normal",
            PRESET_NATURAL: "nature",
            PRESET_SLEEP: "sleep",
            PRESET_AUTO: "auto",
            PRESET_3D: "3Dmode",
        }
        await self._async_set_dp(self._dp_mode, mapping.get(preset_mode, preset_mode))

    async def async_oscillate(self, oscillating: bool) -> None:
        current = str(self._dps.get(self._dp_h_swing, "60"))
        if oscillating:
            target = current if current in {"60", "90", "120", "150"} else "60"
            await self._async_set_dp(self._dp_h_swing, target)
        else:
            await self._async_set_dp(self._dp_h_swing, "Cancel")

    async def _async_set_dp(self, dp: int, value: Any) -> None:
        await self.hass.async_add_executor_job(self.coordinator.set_dp, dp, value)
        await self.coordinator.async_request_refresh()


def _parse_speed_level(raw: Any) -> int:
    if isinstance(raw, int):
        return raw
    if isinstance(raw, str) and raw.startswith("level_"):
        return int(raw.split("_")[1])
    try:
        return int(raw)
    except (ValueError, TypeError):
        return 1


def _format_speed_value(level: int, current_raw: Any) -> int | str:
    if isinstance(current_raw, str) and current_raw.startswith("level_"):
        return f"level_{level}"
    return level
