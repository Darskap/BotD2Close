"""
Сервис для управления статистикой игроков.
"""
import disnake
from typing import List, Optional

from bot.database import Database, Player
from bot.config import config


class StatsService:
    """Сервис для управления статистикой игроков."""
    
    def __init__(self, db: Database, bot: disnake.Client):
        self.db = db
        self.bot = bot
    
    def get_player_stats(self, member: disnake.Member) -> Optional[Player]:
        """Получение статистики игрока.
        
        Args:
            member: Участник Discord.
        
        Returns:
            Статистика игрока или None.
        """
        return self.db.get_player_by_discord(member.id)
    
    def get_player_by_id(self, discord_id: int) -> Optional[Player]:
        """Получение статистики игрока по Discord ID.
        
        Args:
            discord_id: Discord ID игрока.
        
        Returns:
            Статистика игрока или None.
        """
        return self.db.get_player_by_discord(discord_id)
    
    def get_leaderboard(
        self, 
        sort_by: str = "wins",
        min_matches: int = None
    ) -> List[Player]:
        """Получение таблицы лидеров.
        
        Args:
            sort_by: Поле для сортировки (wins/winrate).
            min_matches: Минимальное количество матчей для участия в таблице.
        
        Returns:
            Список игроков отсортированный по указанному полю.
        """
        if min_matches is None:
            min_matches = config.min_matches_for_stats
        
        players = self.db.get_all_players()
        
        # Фильтруем по минимальному количеству матчей
        if min_matches > 0:
            players = [p for p in players if p.games_played >= min_matches]
        
        # Сортируем
        if sort_by == "winrate":
            # Сортируем по винрейту, затем по победам
            players.sort(key=lambda p: (p.winrate, p.wins), reverse=True)
        else:
            # Сортируем по победам
            players.sort(key=lambda p: p.wins, reverse=True)
        
        return players
    
    def get_player_profile(self, member: disnake.Member) -> dict:
        """Получение полного профиля игрока.
        
        Args:
            member: Участник Discord.
        
        Returns:
            Словарь с профилем игрока.
        """
        player = self.db.get_player_by_discord(member.id)
        
        if not player:
            return {
                "exists": False,
                "member": member,
                "games_played": 0,
                "wins": 0,
                "losses": 0,
                "winrate": 0.0,
                "roles": {}
            }
        
        # Определяем предпочитаемые роли
        role_counts = {
            "carry": player.carry_games,
            "mid": player.mid_games,
            "offlane": player.offlane_games,
            "support": player.support_games,
            "hard_support": player.hard_support_games
        }
        
        # Сортируем роли по количеству игр
        sorted_roles = sorted(role_counts.items(), key=lambda x: x[1], reverse=True)
        
        return {
            "exists": True,
            "member": member,
            "games_played": player.games_played,
            "wins": player.wins,
            "losses": player.losses,
            "winrate": player.winrate,
            "roles": role_counts,
            "preferred_roles": [r[0] for r in sorted_roles if r[1] > 0]
        }
    
    def format_stats_embed(
        self, 
        member: disnake.Member,
        color: disnake.Color = disnake.Color.blue()
    ) -> disnake.Embed:
        """Форматирование статистики игрока в Embed.
        
        Args:
            member: Участник Discord.
            color: Цвет Embed.
        
        Returns:
            Embed с статистикой.
        """
        profile = self.get_player_profile(member)
        
        if not profile["exists"]:
            embed = disnake.Embed(
                title=f"Статистика игрока {member.display_name}",
                description="Игрок не найден в базе данных.",
                color=color
            )
            return embed
        
        # Формируем описание ролей
        roles_text = ""
        role_emojis = {
            "carry": "🎯",
            "mid": "⚔️",
            "offlane": "🛡️",
            "support": "❤️",
            "hard_support": "💙"
        }
        
        for role, count in profile["roles"].items():
            if count > 0:
                emoji = role_emojis.get(role, "🎮")
                roles_text += f"{emoji} {role.capitalize()}: {count}\n"
        
        if not roles_text:
            roles_text = "Нет данных о ролях"
        
        embed = disnake.Embed(
            title=f"Статистика игрока {member.display_name}",
            color=color
        )
        
        embed.add_field(
            name="📊 Общая статистика",
            value=f"Игр: **{profile['games_played']}**\n"
                  f"Побед: **{profile['wins']}**\n"
                  f"Поражений: **{profile['losses']}**\n"
                  f"Винрейт: **{profile['winrate']:.1f}%**",
            inline=True
        )
        
        embed.add_field(
            name="🎮 Роли",
            value=roles_text,
            inline=True
        )
        
        if profile["preferred_roles"]:
            pref_roles = ", ".join([
                role_emojis.get(r, "") + " " + r.capitalize() 
                for r in profile["preferred_roles"][:3]
            ])
            embed.add_field(
                name="⭐ Предпочитаемые роли",
                value=pref_roles,
                inline=False
            )
        
        embed.set_thumbnail(member.display_avatar.url)
        
        return embed
    
    def format_leaderboard_embed(
        self,
        players: List[Player],
        guild: disnake.Guild,
        title: str = "Таблица лидеров",
        color: disnake.Color = disnake.Color.gold()
    ) -> disnake.Embed:
        """Форматирование таблицы лидеров в Embed.
        
        Args:
            players: Список игроков.
            guild: Сервер Discord.
            title: Заголовок.
            color: Цвет Embed.
        
        Returns:
            Embed с таблицей лидеров.
        """
        embed = disnake.Embed(
            title=title,
            color=color
        )
        
        if not players:
            embed.description = "Нет данных для отображения."
            return embed
        
        # Формируем таблицу
        lines = []
        
        medals = ["🥇", "🥈", "🥉"]
        
        for i, player in enumerate(players[:10]):
            member = guild.get_member(player.discord_id)
            name = member.display_name if member else f"ID: {player.discord_id}"
            
            medal = medals[i] if i < 3 else f"#{i+1}"
            
            line = f"{medal} **{name}** - {player.wins} побед ({player.winrate:.1f}%)"
            lines.append(line)
        
        embed.description = "\n".join(lines)
        
        embed.set_footer(text=f"Минимум {config.min_matches_for_stats} игр для участия")
        
        return embed
