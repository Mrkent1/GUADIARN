# -*- coding: utf-8 -*-
"""
File cấu hình cho Python test scripts
Đọc config từ config/telegram_config.env
"""

import os
import re

def load_config():
    """Load config từ telegram_config.env"""
    config = {}
    config_path = os.path.join("config", "telegram_config.env")
    
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        config[key.strip()] = value.strip()
    
    return config

# Load config
config = load_config()

# Export các biến cần thiết
TELEGRAM_BOT_TOKEN = config.get('TELEGRAM_TOKEN', '')
TELEGRAM_GROUP_ID = config.get('TELEGRAM_GROUP_ID', '')
ADMIN_IDS = config.get('ADMIN_IDS', '').split(',') if config.get('ADMIN_IDS') else []

# Bot Information
BOT_NAME = config.get('BOT_NAME', 'XML Phi Long Bot')
BOT_USERNAME = config.get('BOT_USERNAME', '@Protectxml_bot')
GROUP_NAME = config.get('GROUP_NAME', 'Xml guardian')

# Security Settings
ADMIN_ONLY = config.get('ADMIN_ONLY', 'true').lower() == 'true'
ANTI_SPAM_COOLDOWN = int(config.get('ANTI_SPAM_COOLDOWN', '5'))
MAX_RESTARTS_PER_WINDOW = int(config.get('MAX_RESTARTS_PER_WINDOW', '3'))
RESTART_WINDOW_MINUTES = int(config.get('RESTART_WINDOW_MINUTES', '10'))
