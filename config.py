"""
Configuration file for BSC transaction builder
"""

# BSC Network Configuration
NETWORKS = {
    "BSC Mainnet": {
        "name": "BSC Mainnet",
        "chain_id": 56,
        "rpc_url": "https://bsc-dataseed1.binance.org/",
        "explorer": "https://bscscan.com",
        "symbol": "BNB",
        "decimals": 18,
    },
    # Future networks can be added here
    # "Ethereum Mainnet": {...},
    # "Polygon Mainnet": {...},
}

# Default network
DEFAULT_NETWORK = "BSC Mainnet"

# Transaction defaults
DEFAULT_GAS_LIMIT = 21000  # Standard transfer gas limit
GAS_PRICE_BUFFER = 1.1  # 10% buffer on gas price estimation

# UI Configuration
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 900
PRIMARY_COLOR = "#F3BA2F"  # BNB yellow
ERROR_COLOR = "#FF5252"
SUCCESS_COLOR = "#4CAF50"
