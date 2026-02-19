"""
Утилиты для проверки прав доступа.
"""
import disnake
from typing import Optional
from bot.config import config


def has_host_role(member: disnake.Member) -> bool:
    """Проверка, есть ли у пользователя роль хоста.
    
    Args:
        member: Участник сервера.
    
    Returns:
        True, если у пользователя есть роль хоста.
    """
    if config.host_role_id == 0:
        return True  # Если роль не настроена, разрешаем всем
    
    return any(role.id == config.host_role_id for role in member.roles)


def has_player_role(member: disnake.Member) -> bool:
    """Проверка, есть ли у пользователя роль игрока.
    
    Args:
        member: Участник сервера.
    
    Returns:
        True, если у пользователя есть роль игрока.
    """
    if config.player_role_id == 0:
        return True  # Если роль не настроена, разрешаем всем
    
    return any(role.id == config.player_role_id for role in member.roles)


def is_banned_member(member: disnake.Member) -> bool:
    """Проверка, забанен ли пользователь.
    
    Args:
        member: Участник сервера.
    
    Returns:
        True, если пользователь забанен.
    """
    if config.banned_role_id == 0:
        return False  # Если роль не настроена, считаем что никто не забанен
    
    return any(role.id == config.banned_role_id for role in member.roles)


def check_host_permissions(member: disnake.Member) -> tuple[bool, str]:
    """Проверка прав на создание матча.
    
    Args:
        member: Участник сервера.
    
    Returns:
        Кортеж (успех, сообщение).
    """
    if not has_host_role(member):
        return False, "У вас нет роли хоста для создания матча."
    
    return True, ""


def check_player_can_join(member: disnake.Member) -> tuple[bool, str]:
    """Проверка, может ли игрок присоединиться к матчу.
    
    Args:
        member: Участник сервера.
    
    Returns:
        Кортеж (успех, сообщение).
    """
    if is_banned_member(member):
        return False, "Вы забанены и не можете присоединяться к матчам."
    
    return True, ""


def check_can_interact_with_match(member: disnake.Member) -> tuple[bool, str]:
    """Проверка, может ли пользователь взаимодействовать с матчем.
    
    Args:
        member: Участник сервера.
    
    Returns:
        Кортеж (успех, сообщение).
    """
    if is_banned_member(member):
        return False, "Вы забанены и не можете взаимодействовать с матчами."
    
    return True, ""


def get_member_display_name(member: disnake.Member) -> str:
    """Получение отображаемого имени участника.
    
    Args:
        member: Участник сервера.
    
    Returns:
        Отображаемое имя.
    """
    return member.display_name


async def send_dm(user: disnake.User, content: str, **kwargs) -> bool:
    """Отправка личного сообщения пользователю.
    
    Args:
        user: Пользователь Discord.
        content: Содержание сообщения.
        **kwargs: Дополнительные параметры для send().
    
    Returns:
        True, если сообщение отправлено успешно.
    """
    try:
        dm_channel = user.dm_channel
        if dm_channel is None:
            dm_channel = await user.create_dm()
        
        await dm_channel.send(content, **kwargs)
        return True
    except Exception:
        return False
