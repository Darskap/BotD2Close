"""
Конфигурация бота.
Загружает настройки из config.json и переменных окружения.
"""
import json
import os
from pathlib import Path
from typing import Optional


class Config:
    """Конфигурация приложения."""
    
    def __init__(self):
        self._load_config()
    
    def _load_config(self):
        """Загрузка конфигурации из config.json."""
        config_path = Path(__file__).parent.parent / "config.json"
        
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # Токен бота
        self.token: str = data.get("token", "")
        
        # ID приложения бота
        self.app_id: int = int(data.get("app_id", 0))
        
        # Имя бота
        self.bot_name: str = data.get("bot_name", "Bot")
        
        # Префикс команд (для совместимости)
        self.prefix: str = data.get("prefix", "!")
        
        # Настройки базы данных
        self.database_url: str = data.get("database_url", "sqlite:///bot.db")
        
        # ID ролей
        self.roles: dict = data.get("roles", {})
        self.host_role_id: int = int(self.roles.get("host", 0))
        self.player_role_id: int = int(self.roles.get("player", 0))
        self.banned_role_id: int = int(self.roles.get("banned", 0))
        
        # ID каналов
        self.channels: dict = data.get("channels", {})
        self.registration_channel_id: int = int(self.channels.get("registration", 0))
        self.match_logs_channel_id: int = int(self.channels.get("match_logs", 0))
        
        # ID категорий
        self.categories: dict = data.get("categories", {})
        
        # Настройки матчей
        self.max_players: int = data.get("max_players", 10)
        self.min_matches_for_stats: int = data.get("min_matches_for_stats", 5)
        
        # Настройки логирования
        self.log_level: str = data.get("log_level", "INFO")
        
        # Режим отладки
        self.debug: bool = data.get("debug", False)
    
    def reload(self):
        """Перезагрузка конфигурации."""
        self._load_config()


# Глобальный экземпляр конфигурации
config = Config()
