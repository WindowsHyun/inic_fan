DOMAIN = "inic_fan"

# Setup mode
CONF_SETUP_MODE = "setup_mode"
SETUP_MODE_CLOUD = "cloud"
SETUP_MODE_MANUAL = "manual"

# Cloud auth
CONF_EMAIL = "email"
CONF_PASSWORD = "password"
CONF_REGION = "region"
CONF_COUNTRY_CODE = "country_code"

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

DEFAULT_PORT = 6668
DEFAULT_PROTOCOL_VERSION = 3.3
DEFAULT_SCAN_INTERVAL = 30
DEFAULT_SPEED_COUNT = 4
DEFAULT_REGION = "us"
DEFAULT_COUNTRY_CODE = "82"  # Korea

REGIONS = {
    "us": "America / Asia-Pacific (Korea)",
    "eu": "Europe",
    "cn": "China",
    "in": "India",
}

# Tuya standard fan DPs
DEFAULT_DP_SWITCH = 1
DEFAULT_DP_MODE = 2
DEFAULT_DP_SPEED = 3
DEFAULT_DP_H_SWING = 8
DEFAULT_DP_V_SWING = 9
DEFAULT_DP_CHILD_LOCK = 12

PRESET_NORMAL = "normal"
PRESET_NATURAL = "natural"
PRESET_SLEEP = "sleep"
PRESET_MODES = [PRESET_NORMAL, PRESET_NATURAL, PRESET_SLEEP]
