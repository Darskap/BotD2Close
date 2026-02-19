"""
Сервис для управления матчами.
"""
import disnake
from typing import Optional, List
from datetime import datetime

from bot.database import Database, Match, MatchStatus, MatchMode
from bot.config import config
from bot.utils.generators import (
    generate_lobby_name,
    generate_lobby_password,
    generate_category_name,
    generate_channel_names,
    generate_role_name
)


class MatchService:
    """Сервис для управления матчами."""
    
    def __init__(self, db: Database, bot: disnake.Client):
        self.db = db
        self.bot = bot
    
    async def create_match(self, host: disnake.Member, mode: str) -> Match:
        """Создание нового матча.
        
        Args:
            host: Участник, создающий матч (хост).
            mode: Режим матча (random/captains).
        
        Returns:
            Созданный матч.
        
        Raises:
            ValueError: Если хост уже имеет активный матч.
        """
        # Проверяем, есть ли у хоста активный матч
        existing_match = self.db.get_host_active_match(host.id)
        if existing_match:
            raise ValueError("У вас уже есть активный матч.")
        
        # Создаём матч в БД
        match = self.db.create_match(host.id, mode)
        
        return match
    
    def get_match(self, match_id: int) -> Optional[Match]:
        """Получение матча по ID.
        
        Args:
            match_id: ID матча.
        
        Returns:
            Матч или None, если не найден.
        """
        return self.db.get_match(match_id)
    
    def get_active_matches(self) -> List[Match]:
        """Получение всех активных матчей.
        
        Returns:
            Список активных матчей.
        """
        return self.db.get_active_matches()
    
    def get_host_active_match(self, host_id: int) -> Optional[Match]:
        """Получение активного матча хоста.
        
        Args:
            host_id: ID хоста.
        
        Returns:
            Активный матч или None.
        """
        return self.db.get_host_active_match(host_id)
    
    async def update_match_status(self, match_id: int, status: MatchStatus):
        """Обновление статуса матча.
        
        Args:
            match_id: ID матча.
            status: Новый статус.
        """
        self.db.update_match(match_id, status=status.value)
    
    async def start_match(self, match: Match, guild: disnake.Guild) -> Match:
        """Запуск матча - создание категорий, каналов и ролей.
        
        Args:
            match: Матч для запуска.
            guild: Сервер Discord.
        
        Returns:
            Обновлённый матч.
        """
        # Генерация данных
        lobby_name = generate_lobby_name()
        lobby_password = generate_lobby_password()
        category_name = generate_category_name(match.id)
        channel_names = generate_channel_names(match.id)
        
        # Создание категории
        category = await guild.create_category(category_name)
        
        # Создание текстовых каналов
        radiant_text = await guild.create_text_channel(
            channel_names["radiant_text"],
            category=category
        )
        dire_text = await guild.create_text_channel(
            channel_names["dire_text"],
            category=category
        )
        match_general = await guild.create_text_channel(
            channel_names["match_general"],
            category=category
        )
        
        # Создание голосовых каналов
        radiant_voice = await guild.create_voice_channel(
            channel_names["radiant_voice"],
            category=category,
            user_limit=6
        )
        dire_voice = await guild.create_voice_channel(
            channel_names["dire_voice"],
            category=category,
            user_limit=6
        )
        
        # Создание ролей
        radiant_role = await guild.create_role(
            name=generate_role_name(match.id, "radiant"),
            color=disnake.Color.green(),
            mentionable=True
        )
        dire_role = await guild.create_role(
            name=generate_role_name(match.id, "dire"),
            color=disnake.Color.red(),
            mentionable=True
        )
        
        # Настройка прав доступа для каналов
        # Radiant каналы
        await radiant_text.set_permissions(radiant_role, read_messages=True, send_messages=True)
        await radiant_text.set_permissions(dire_role, read_messages=False)
        
        # Dire каналы
        await dire_text.set_permissions(dire_role, read_messages=True, send_messages=True)
        await dire_text.set_permissions(radiant_role, read_messages=False)
        
        # Обновляем данные матча в БД
        self.db.update_match(
            match.id,
            status=MatchStatus.ONGOING.value,
            lobby_name=lobby_name,
            lobby_password=lobby_password,
            radiant_role_id=radiant_role.id,
            dire_role_id=dire_role.id,
            category_id=category.id,
            radiant_text_id=radiant_text.id,
            radiant_voice_id=radiant_voice.id,
            dire_text_id=dire_text.id,
            dire_voice_id=dire_voice.id,
            match_general_id=match_general.id,
            started_at=datetime.now().isoformat()
        )
        
        return self.db.get_match(match.id)
    
    async def finish_match(self, match: Match, winner: str) -> Match:
        """Завершение матча.
        
        Args:
            match: Матч.
            winner: Победившая команда (radiant/dire).
        
        Returns:
            Обновлённый матч.
        """
        # Обновляем статус и победителя
        self.db.update_match(
            match.id,
            status=MatchStatus.FINISHED.value,
            winner=winner,
            finished_at=datetime.now().isoformat()
        )
        
        # Обновляем статистику игроков
        for player in match.players:
            if player.team == winner:
                won = True
            else:
                won = False
            
            role_str = player.role.value if player.role else "support"
            self.db.update_player_stats(player.player_id, won, role_str)
        
        return self.db.get_match(match.id)
    
    async def cancel_match(self, match: Match, guild: disnake.Guild):
        """Отмена матча.
        
        Args:
            match: Матч.
            guild: Сервер Discord.
        """
        # Удаляем каналы и роли если они были созданы
        if match.category_id:
            category = guild.get_channel(match.category_id)
            if category:
                await category.delete()
        
        if match.radiant_role_id:
            role = guild.get_role(match.radiant_role_id)
            if role:
                await role.delete()
        
        if match.dire_role_id:
            role = guild.get_role(match.dire_role_id)
            if role:
                await role.delete()
        
        # Обновляем статус матча
        self.db.update_match(
            match.id,
            status=MatchStatus.CANCELLED.value,
            finished_at=datetime.now().isoformat()
        )
    
    async def cleanup_match(self, match: Match, guild: disnake.Guild):
        """Очистка ресурсов матча после завершения.
        
        Args:
            match: Матч.
            guild: Сервер Discord.
        """
        # Удаляем роли у игроков
        for player in match.players:
            member = guild.get_member(player.player_id)
            if member:
                if match.radiant_role_id:
                    role = guild.get_role(match.radiant_role_id)
                    if role:
                        await member.remove_roles(role)
                if match.dire_role_id:
                    role = guild.get_role(match.dire_role_id)
                    if role:
                        await member.remove_roles(role)
        
        # Удаляем каналы и роли
        if match.category_id:
            category = guild.get_channel(match.category_id)
            if category:
                try:
                    await category.delete()
                except Exception:
                    pass
        
        if match.radiant_role_id:
            role = guild.get_role(match.radiant_role_id)
            if role:
                try:
                    await role.delete()
                except Exception:
                    pass
        
        if match.dire_role_id:
            role = guild.get_role(match.dire_role_id)
            if role:
                try:
                    await role.delete()
                except Exception:
                    pass
    
    async def restore_matches(self, guild: disnake.Guild):
        """Восстановление активных матчей после перезагрузки бота.
        
        Args:
            guild: Сервер Discord.
        """
        active_matches = self.get_active_matches()
        
        for match in active_matches:
            # Проверяем, существуют ли ещё каналы
            if match.category_id:
                category = guild.get_channel(match.category_id)
                if category is None:
                    # Каналы были удалены, нужно восстановить или отменить матч
                    # Для простоты - отменяем матч
                    await self.cancel_match(match, guild)
