"""
Утилиты для генерации данных.
"""
import random
import string
from typing import List


def generate_lobby_name() -> str:
    """Генерация случайного названия лобби.
    
    Returns:
        Название лобби в формате "Match-{random}".
    """
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"Match-{random_part}"


def generate_lobby_password() -> str:
    """Генерация случайного пароля для лобби.
    
    Returns:
        Пароль из 8 символов (буквы и цифры).
    """
    return ''.join(random.choices(string.ascii_letters + string.digits, k=8))


def generate_category_name(match_id: int) -> str:
    """Генерация названия категории для матча.
    
    Args:
        match_id: ID матча.
    
    Returns:
        Название категории.
    """
    return f"Match #{match_id}"


def generate_channel_names(match_id: int) -> dict:
    """Генерация названий каналов для матча.
    
    Args:
        match_id: ID матча.
    
    Returns:
        Словарь с названиями каналов.
    """
    return {
        "radiant_text": f"radiant-{match_id}",
        "radiant_voice": f"Radiant-{match_id}",
        "dire_text": f"dire-{match_id}",
        "dire_voice": f"Dire-{match_id}",
        "match_general": f"match-{match_id}"
    }


def generate_role_name(match_id: int, team: str) -> str:
    """Генерация названия роли для команды.
    
    Args:
        match_id: ID матча.
        team: Название команды (radiant/dire).
    
    Returns:
        Название роли.
    """
    return f"Match#{match_id}-{team.capitalize()}"


# === Роли Dota 2 ===
DOTA_ROLES = [
    "carry",
    "mid", 
    "offlane",
    "support",
    "hard_support"
]

DOTA_ROLES_RU = {
    "carry": "Керри",
    "mid": "Мидер",
    "offlane": "Оффлейн",
    "support": "Саппорт",
    "hard_support": "Хардсаппорт"
}

DOTA_ROLES_EMOJI = {
    "carry": "🎯",
    "mid": "⚔️",
    "offlane": "🛡️",
    "support": "❤️",
    "hard_support": "💙"
}

MAX_PER_ROLE = 2


def get_role_limit(role: str) -> int:
    """Получение лимита игроков на роль.
    
    Args:
        role: Роль.
    
    Returns:
        Максимальное количество игроков на роль.
    """
    return MAX_PER_ROLE


def get_role_display_name(role: str) -> str:
    """Получение отображаемого имени роли.
    
    Args:
        role: Роль.
    
    Returns:
        Русское название роли.
    """
    return DOTA_ROLES_RU.get(role, role)


def get_role_emoji(role: str) -> str:
    """Получение эмодзи роли.
    
    Args:
        role: Роль.
    
    Returns:
        Эмодзи роли.
    """
    return DOTA_ROLES_EMOJI.get(role, "🎮")
