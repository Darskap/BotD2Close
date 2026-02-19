"""
Сервис для управления регистрацией игроков.
"""
import disnake
from typing import Optional, List

from bot.database import Database, Match, MatchPlayer, MatchStatus, Role
from bot.config import config
from bot.utils.generators import (
    DOTA_ROLES,
    get_role_limit,
    get_role_display_name,
    get_role_emoji
)
from bot.utils.permissions import check_player_can_join


class RegistrationService:
    """Сервис для управления регистрацией игроков."""
    
    def __init__(self, db: Database, bot: disnake.Client):
        self.db = db
        self.bot = bot
    
    async def register_player(
        self, 
        match: Match, 
        member: disnake.Member, 
        role: str
    ) -> tuple[bool, str]:
        """Регистрация игрока в матче.
        
        Args:
            match: Матч.
            member: Участник.
            role: Роль (carry/mid/offlane/support/hard_support).
        
        Returns:
            Кортеж (успех, сообщение).
        """
        # Проверяем, не забанен ли игрок
        can_join, reason = check_player_can_join(member)
        if not can_join:
            return False, reason
        
        # Проверяем статус матча
        if match.status not in [MatchStatus.REGISTRATION, MatchStatus.FULL]:
            return False, "Регистрация в этот матч закрыта."
        
        # Проверяем роль
        if role not in DOTA_ROLES:
            return False, "Неверная роль."
        
        # Проверяем, не зарегистрирован ли уже игрок
        player = self.db.get_player_by_discord(member.id)
        if player:
            existing = self.db.get_player_in_match(match.id, player.id)
            if existing:
                return False, "Вы уже зарегистрированы в этом матче."
        
        # Проверяем лимит на роль
        role_count = len(self.db.get_players_by_role(match.id, role))
        if role_count >= get_role_limit(role):
            role_name = get_role_display_name(role)
            return False, f"Роль {role_name} уже заполнена."
        
        # Проверяем общее количество игроков
        player_count = self.db.get_match_player_count(match.id)
        if player_count >= config.max_players:
            return False, "Матч уже полон."
        
        # Получаем или создаём игрока
        db_player = self.db.get_or_create_player(member.id)
        
        # Регистрируем игрока
        self.db.add_player_to_match(match.id, db_player.id, role)
        
        # Проверяем, стал ли матч полным
        new_count = self.db.get_match_player_count(match.id)
        if new_count >= config.max_players:
            self.db.update_match(match.id, status=MatchStatus.FULL.value)
        
        return True, f"Вы зарегистрированы как {get_role_display_name(role)} {get_role_emoji(role)}"
    
    async def unregister_player(
        self, 
        match: Match, 
        member: disnake.Member
    ) -> tuple[bool, str]:
        """Отмена регистрации игрока.
        
        Args:
            match: Матч.
            member: Участник.
        
        Returns:
            Кортеж (успех, сообщение).
        """
        # Проверяем статус матча
        if match.status not in [MatchStatus.REGISTRATION, MatchStatus.FULL]:
            return False, "Нельзя отменить регистрацию в этом матче."
        
        # Получаем игрока
        player = self.db.get_player_by_discord(member.id)
        if not player:
            return False, "Вы не зарегистрированы в этом матче."
        
        # Проверяем, зарегистрирован ли игрок в этом матче
        existing = self.db.get_player_in_match(match.id, player.id)
        if not existing:
            return False, "Вы не зарегистрированы в этом матче."
        
        # Удаляем игрока
        self.db.remove_player_from_match(match.id, player.id)
        
        # Если матч был полным, возвращаем статус регистрации
        if match.status == MatchStatus.FULL:
            player_count = self.db.get_match_player_count(match.id)
            if player_count < config.max_players:
                self.db.update_match(match.id, status=MatchStatus.REGISTRATION.value)
        
        return True, "Вы отменили регистрацию."
    
    def get_match_players(
        self, 
        match: Match, 
        guild: disnake.Guild
    ) -> List[dict]:
        """Получение списка игроков матча с информацией об участниках.
        
        Args:
            match: Матч.
            guild: Сервер Discord.
        
        Returns:
            Список игроков с информацией.
        """
        players = []
        
        for mp in match.players:
            member = guild.get_member(mp.player_id)
            if member:
                role_str = mp.role.value if mp.role else "unknown"
                players.append({
                    "member": member,
                    "match_player": mp,
                    "role": role_str,
                    "role_display": get_role_display_name(role_str),
                    "role_emoji": get_role_emoji(role_str),
                    "team": mp.team,
                    "is_captain": mp.is_captain
                })
        
        return players
    
    def get_registration_status(self, match: Match) -> dict:
        """Получение статуса регистрации.
        
        Args:
            match: Матч.
        
        Returns:
            Словарь с информацией о ролях.
        """
        status = {
            "total": self.db.get_match_player_count(match.id),
            "max": config.max_players,
            "roles": {}
        }
        
        for role in DOTA_ROLES:
            players = self.db.get_players_by_role(match.id, role)
            status["roles"][role] = {
                "count": len(players),
                "limit": get_role_limit(role),
                "display": get_role_display_name(role),
                "emoji": get_role_emoji(role)
            }
        
        return status
    
    async def is_player_registered(
        self, 
        match: Match, 
        member: disnake.Member
    ) -> bool:
        """Проверка, зарегистрирован ли игрок в матче.
        
        Args:
            match: Матч.
            member: Участник.
        
        Returns:
            True, если игрок зарегистрирован.
        """
        player = self.db.get_player_by_discord(member.id)
        if not player:
            return False
        
        existing = self.db.get_player_in_match(match.id, player.id)
        return existing is not None
