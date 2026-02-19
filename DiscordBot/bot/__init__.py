"""
Discord бот для управления матчами Dota 2.
"""
from bot.config import config
from bot.database import init_database

__version__ = "1.0.0"
__all__ = ["config", "init_database"]
