"""
Инициализация базы данных.
"""
from .models import Database, Match, MatchPlayer, Player, Ban, MatchStatus, MatchMode, Role, BanType


def init_database(db_path: str = "bot.db") -> Database:
    """Инициализация базы данных.
    
    Args:
        db_path: Путь к файлу базы данных.
    
    Returns:
        Инициализированный объект Database.
    """
    db = Database(db_path)
    db.create_tables()
    return db


__all__ = [
    "Database",
    "Match",
    "MatchPlayer", 
    "Player",
    "Ban",
    "MatchStatus",
    "MatchMode",
    "Role",
    "BanType",
    "init_database"
]
