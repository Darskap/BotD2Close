"""
Сервис для управления командами.
"""
import disnake
import random
from typing import List, Optional

from bot.database import Database, Match, MatchPlayer, MatchStatus, Role
from bot.config import config
from bot.utils.generators import DOTA_ROLES, get_role_display_name


class TeamService:
    """Сервис для управления командами."""
    
    def __init__(self, db: Database, bot: disnake.Client):
        self.db = db
        self.bot = bot
    
    async def distribute_random_teams(
        self, 
        match: Match, 
        guild: disnake.Guild
    ) -> tuple[List[MatchPlayer], List[MatchPlayer]]:
        """Случайное распределение игроков по командам.
        
        Args:
            match: Матч.
            guild: Сервер Discord.
        
        Returns:
            Кортеж (команда Radiant, команда Dire).
        """
        players = match.players
        
        # Перемешиваем игроков
        random.shuffle(players)
        
        # Распределяем игроков
        radiant_team = []
        dire_team = []
        
        # Балансировка по ролям
        roles_players = {role: [] for role in DOTA_ROLES}
        for p in players:
            if p.role:
                roles_players[p.role.value].append(p)
        
        # Распределяем по ролям
        for role, role_players in roles_players.items():
            random.shuffle(role_players)
            for i, p in enumerate(role_players):
                if i % 2 == 0:
                    radiant_team.append(p)
                else:
                    dire_team.append(p)
        
        # Обновляем команды в БД
        for p in radiant_team:
            self.db.update_match_player(match.id, p.player_id, team="radiant")
        
        for p in dire_team:
            self.db.update_match_player(match.id, p.player_id, team="dire")
        
        # Назначаем роли игрокам
        await self.assign_team_roles(match, guild, radiant_team, dire_team)
        
        return radiant_team, dire_team
    
    async def assign_captains(
        self, 
        match: Match, 
        captain1_id: int, 
        captain2_id: int
    ) -> tuple[bool, str]:
        """Назначение капитанов команд.
        
        Args:
            match: Матч.
            captain1_id: Discord ID первого капитана.
            captain2_id: Discord ID второго капитана.
        
        Returns:
            Кортеж (успех, сообщение).
        """
        if captain1_id == captain2_id:
            return False, "Капитаны должны быть разными игроками."
        
        # Проверяем, что оба игрока зарегистрированы
        player1 = self.db.get_player_by_discord(captain1_id)
        player2 = self.db.get_player_by_discord(captain2_id)
        
        if not player1 or not player2:
            return False, "Оба капитана должны быть зарегистрированы в матче."
        
        mp1 = self.db.get_player_in_match(match.id, player1.id)
        mp2 = self.db.get_player_in_match(match.id, player2.id)
        
        if not mp1 or not mp2:
            return False, "Оба капитана должны быть зарегистрированы в матче."
        
        # Назначаем капитанов
        self.db.update_match_player(match.id, player1.id, is_captain=1)
        self.db.update_match_player(match.id, player2.id, is_captain=1)
        
        return True, "Капитаны назначены."
    
    async def pick_player(
        self, 
        match: Match, 
        captain_id: int, 
        player_id: int, 
        team: str
    ) -> tuple[bool, str]:
        """Выбор игрока капитаном (режим капитанов).
        
        Args:
            match: Матч.
            captain_id: ID капитана.
            player_id: ID выбранного игрока.
            team: Команда (radiant/dire).
        
        Returns:
            Кортеж (успех, сообщение).
        """
        # Проверяем, что игрок ещё не в команде
        player = self.db.get_player_by_discord(player_id)
        if not player:
            return False, "Игрок не найден."
        
        mp = self.db.get_player_in_match(match.id, player.id)
        if not mp:
            return False, "Игрок не зарегистрирован в матче."
        
        if mp.team:
            return False, "Игрок уже в команде."
        
        # Проверяем, что капитан уже выбрал другого капитана
        captain = self.db.get_player_by_discord(captain_id)
        if not captain:
            return False, "Капитан не найден."
        
        captain_mp = self.db.get_player_in_match(match.id, captain.id)
        if not captain_mp or not captain_mp.is_captain:
            return False, "Вы не капитан."
        
        # Назначаем игрока в команду
        self.db.update_match_player(match.id, player.id, team=team)
        
        return True, f"Игрок добавлен в команду {team}."
    
    async def assign_team_roles(
        self, 
        match: Match, 
        guild: disnake.Guild,
        radiant_team: List[MatchPlayer],
        dire_team: List[MatchPlayer]
    ):
        """Назначение ролей Discord игрокам команд.
        
        Args:
            match: Матч.
            guild: Сервер Discord.
            radiant_team: Игроки команды Radiant.
            dire_team: Игроки команды Dire.
        """
        # Получаем роли
        radiant_role = guild.get_role(match.radiant_role_id) if match.radiant_role_id else None
        dire_role = guild.get_role(match.dire_role_id) if match.dire_role_id else None
        
        if not radiant_role or not dire_role:
            return
        
        # Назначаем роли игрокам Radiant
        for mp in radiant_team:
            member = guild.get_member(mp.player_id)
            if member:
                try:
                    await member.add_roles(radiant_role)
                    if dire_role in member.roles:
                        await member.remove_roles(dire_role)
                except Exception:
                    pass
        
        # Назначаем роли игрокам Dire
        for mp in dire_team:
            member = guild.get_member(mp.player_id)
            if member:
                try:
                    await member.add_roles(dire_role)
                    if radiant_role in member.roles:
                        await member.remove_roles(radiant_role)
                except Exception:
                    pass
    
    def get_team_players(
        self, 
        match: Match, 
        team: str
    ) -> List[MatchPlayer]:
        """Получение списка игроков команды.
        
        Args:
            match: Матч.
            team: Название команды (radiant/dire).
        
        Returns:
            Список игроков команды.
        """
        return [p for p in match.players if p.team == team]
    
    def get_captains(self, match: Match) -> List[MatchPlayer]:
        """Получение списка капитанов.
        
        Args:
            match: Матч.
        
        Returns:
            Список капитанов.
        """
        return [p for p in match.players if p.is_captain]
    
    async def swap_teams(self, match: Match, guild: disnake.Guild):
        """Обмен командами (все игроки Radiant <-> Dire).
        
        Args:
            match: Матч.
            guild: Сервер Discord.
        """
        radiant_players = self.get_team_players(match, "radiant")
        dire_players = self.get_team_players(match, "dire")
        
        # Меняем команды в БД
        for p in radiant_players:
            self.db.update_match_player(match.id, p.player_id, team="dire")
        
        for p in dire_players:
            self.db.update_match_player(match.id, p.player_id, team="radiant")
        
        # Переназначаем роли
        await self.assign_team_roles(match, guild, radiant_players, dire_players)
    
    async def remove_player_from_team(
        self, 
        match: Match, 
        player_id: int
    ) -> tuple[bool, str]:
        """Удаление игрока из команды.
        
        Args:
            match: Матч.
            player_id: ID игрока.
        
        Returns:
            Кортеж (успех, сообщение).
        """
        player = self.db.get_player_by_discord(player_id)
        if not player:
            return False, "Игрок не найден."
        
        mp = self.db.get_player_in_match(match.id, player.id)
        if not mp or not mp.team:
            return False, "Игрок не в команде."
        
        # Удаляем из команды
        self.db.update_match_player(match.id, player.id, team=None)
        
        # Удаляем роль Discord
        guild = self.bot.get_guild(guild_id)  # Нужно получить guild
        if guild and match.radiant_role_id and match.dire_role_id:
            member = guild.get_member(player_id)
            if member:
                radiant_role = guild.get_role(match.radiant_role_id)
                dire_role = guild.get_role(match.dire_role_id)
                if radiant_role:
                    await member.remove_roles(radiant_role)
                if dire_role:
                    await member.remove_roles(dire_role)
        
        return True, "Игрок удалён из команды."
