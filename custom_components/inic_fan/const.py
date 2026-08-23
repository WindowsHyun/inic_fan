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
DEFAULT_DP_V_SWING = 9
DEFAULT_DP_CHILD_LOCK = 12
DEFAULT_DP_COUNTDOWN = 22

PRESET_NORMAL = "normal"
PRESET_NATURAL = "natural"
PRESET_SLEEP = "sleep"
PRESET_MODES = [PRESET_NORMAL, PRESET_NATURAL, PRESET_SLEEP]

SWING_ANGLE_OPTIONS = ["60", "90"]
COUNTDOWN_OPTIONS = ["cancel", "1h", "2h", "4h"]
