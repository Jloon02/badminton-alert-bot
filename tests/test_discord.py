# test_discord.py
import requests
from config import *

WEBHOOK_URL = DISCORD_WEBHOOK_URL

requests.post(
    WEBHOOK_URL,
    json={"content": "✅ Discord webhook test successful"},
    timeout=10,
)
