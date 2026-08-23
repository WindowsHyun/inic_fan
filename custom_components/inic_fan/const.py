DOMAIN = "inic_fan"

# Device connection
CONF_LOCAL_KEY = "local_key"
CONF_DEVICE_ID = "device_id"
CONF_HOST = "host"
CONF_PROTOCOL_VERSION = "protocol_version"
CONF_SPEED_COUNT = "speed_count"

# DP overrides (advanced)
CONF_DP_SWITCH = "dp_switch"
CONF_DP_MODE = "dp_mode"
CONF_DP_SPEED = "dp_speed"
CONF_DP_H_SWING = "dp_h_swing"
CONF_DP_V_SWING = "dp_v_swing"
CONF_DP_CHILD_LOCK = "dp_child_lock"
CONF_DP_COUNTDOWN = "dp_countdown"
CONF_DP_MUTE = "dp_mute"
CONF_DP_MEMORY = "dp_memory"

DEFAULT_PORT = 6668
DEFAULT_PROTOCOL_VERSION = 3.3
DEFAULT_SCAN_INTERVAL = 30
# Tuya spec v1.1 for iSC02 (category fs): fan_speed_percent min=1 max=10
DEFAULT_SPEED_COUNT = 10
# Tuya standard fan DPs
DEFAULT_DP_SWITCH = 1
DEFAULT_DP_MODE = 2
DEFAULT_DP_SPEED = 3
DEFAULT_DP_H_SWING = 7
DEFAULT_DP_V_SWING = 6
DEFAULT_DP_CHILD_LOCK = 12
DEFAULT_DP_COUNTDOWN = 22
DEFAULT_DP_MUTE = 101
DEFAULT_DP_MEMORY = 102

PRESET_NORMAL = "normal"
PRESET_NATURAL = "nature"
PRESET_SLEEP = "sleep"
PRESET_AUTO = "auto"
PRESET_3D = "3Dmode"
PRESET_MODES = [PRESET_NORMAL, PRESET_NATURAL, PRESET_SLEEP, PRESET_AUTO, PRESET_3D]

H_SWING_RAW_TO_OPTION = {
    "Cancel": "해제",
    "0": "해제",
    "60": "60°",
    "90": "90°",
    "120": "120°",
    "150": "150°",
}
H_SWING_OPTION_TO_RAW = {
    "해제": "Cancel",
    "60°": "60",
    "90°": "90",
    "120°": "120",
    "150°": "150",
}
H_SWING_OPTIONS = list(H_SWING_OPTION_TO_RAW)
V_SWING_RAW_TO_OPTION = {"Stop": "아니오", "Run": "예"}
V_SWING_OPTION_TO_RAW = {"아니오": "Stop", "예": "Run"}
V_SWING_OPTIONS = list(V_SWING_OPTION_TO_RAW)
COUNTDOWN_OPTIONS = ["cancel", "1h", "2h", "4h", "8h", "12h"]
