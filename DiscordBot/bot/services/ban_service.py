"""
Сервис для управления банами игроков.
"""
import disnake
from typing import List, Optional
from datetime import datetime, timedelta

from bot.database import Database, Ban, BanType


class BanService:
    """Сервис для управления банами."""
    
    def __init__(self, db: Database, bot: disnake.Client):
        self.db = db
        self.bot = bot
    
    async def ban_player(
        self,
        member: disnake.Member,
        host: disnake.Member,
        ban_type: str,
        reason: str,
        duration_days: int = None
    ) -> tuple[bool, str]:
        """Бан игрока.
        
        Args:
            member: Участник для бана.
            host: Хост, который банит.
            ban_type: Тип бана (temporary/permanent).
            reason: Причина бана.
            duration_days: Срок бана в днях (для временного бана).
        
        Returns:
            Кортеж (успех, сообщение).
        """
        # Получаем игрока
        player = self.db.get_player_by_discord(member.id)
        if not player:
            # Создаём игрока
            player = self.db.get_or_create_player(member.id)
        
        # Проверяем, не забанен ли уже игрок
        if self.db.is_banned(player.id):
            return False, "Игрок уже забанен."
        
        # Вычисляем время окончания бана
        expires_at = None
        if ban_type == BanType.TEMPORARY.value and duration_days:
            expires_at = (datetime.now() + timedelta(days=duration_days)).isoformat()
        
        # Добавляем бан
        self.db.add_ban(
            player_id=player.id,
            host_id=host.id,
            ban_type=ban_type,
            reason=reason,
            expires_at=expires_at
        )
        
        # Назначаем роль бана если настроена
        # (здесь можно добавить логику для назначения роли бана)
        
        return True, f"Игрок {member.display_name} был забанен."
    
    async def unban_player(
        self,
        member: disnake.Member,
        host: disnake.Member
    ) -> tuple[bool, str]:
        """Разбан игрока.
        
        Args:
            member: Участник для разбана.
            host: Хост, который разбанивает.
        
        Returns:
            Кортеж (успех, сообщение).
        """
        # Получаем игрока
        player = self.db.get_player_by_discord(member.id)
        if not player:
            return False, "Игрок не найден в базе данных."
        
        # Провяем, есть ли активные баны
        bans = self.db.get_active_bans(player.id)
        if not bans:
            return False, "Игрок не забанен."
        
        # Удаляем все баны
        for ban in bans:
            self.db.remove_ban(ban.id)
        
        # Удаляем роль бана если настроена
        # (здесь можно добавить логику для удаления роли бана)
        
        return True, f"Игрок {member.display_name} был разбанен."
    
    def is_banned(self, member: disnake.Member) -> bool:
        """Проверка, забанен ли игрок.
        
        Args:
            member: Участник.
        
        Returns:
            True, если игрок забанен.
        """
        player = self.db.get_player_by_discord(member.id)
        if not player:
            return False
        
        return self.db.is_banned(player.id)
    
    def get_active_bans(self, member: disnake.Member) -> List[Ban]:
        """Получение активных банов игрока.
        
        Args:
            member: Участник.
        
        Returns:
            Список активных банов.
        """
        player = self.db.get_player_by_discord(member.id)
        if not player:
            return []
        
        return self.db.get_active_bans(player.id)
    
    def get_all_bans(self, guild: disnake.Guild) -> List[dict]:
        """Получение всех банов с информацией об участниках.
        
        Args:
            guild: Сервер Discord.
        
        Returns:
            Список банов с информацией.
        """
        bans = self.db.get_all_bans()
        result = []
        
        for ban in bans:
            member = guild.get_member(ban.player_id)
            host = guild.get_member(ban.host_id)
            
            result.append({
                "ban": ban,
                "member": member,
                "host": host,
                "member_name": member.display_name if member else f"ID: {ban.player_id}",
                "host_name": host.display_name if host else f"ID: {ban.host_id}",
                "is_active": datetime.fromisoformat(ban.expires_at.replace('Z', '+00:00')) > datetime.now() if ban.expires_at else True
            })
        
        return result
    
    def format_ban_info(self, member: disnake.Member) -> str:
        """Формирование информации о бане игрока.
        
        Args:
            member: Участник.
        
        Returns:
            Строка с информацией о бане.
        """
        bans = self.get_active_bans(member)
        
        if not bans:
            return "Игрок не забанен."
        
        lines = []
        for ban in bans:
            ban_type = "Временный" if ban.ban_type == BanType.TEMPORARY else "Постоянный"
            
            if ban.expires_at:
                expires = datetime.fromisoformat(ban.expires_at.replace('Z', '+00:00'))
                expires_str = expires.strftime("%d.%m.%Y %H:%M")
                lines.append(f"- {ban_type} бан до {expires_str}")
            else:
                lines.append(f"- {ban_type} бан")
            
            if ban.reason:
                lines.append(f"  Причина: {ban.reason}")
        
        return "\n".join(lines)
    
    async def check_and_expire_bans(self):
        """Проверка и истечение временных банов.
        
        Примечание: В SQLite это обрабатывается автоматически запросами,
        но эта функция может использоваться для логирования или дополнительных действий.
        """
        # SQLite автоматически обрабатывает истечение банов в запросах,
        # поэтому здесь можно добавить дополнительную логику
        # например, отправку уведомлений об истечении бана
        pass
