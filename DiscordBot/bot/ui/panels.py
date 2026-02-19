"""
Панели (Embed) для UI бота.
"""
import disnake
from typing import List, Optional

from bot.database import Match, MatchStatus, MatchMode
from bot.utils.generators import get_role_display_name, get_role_emoji


def create_match_panel(match: Match, guild: disnake.Guild) -> disnake.Embed:
    """Создание панели матча.
    
    Args:
        match: Матч.
        guild: Сервер Discord.
    
    Returns:
        Embed панель.
    """
    status_colors = {
        MatchStatus.REGISTRATION: disnake.Color.blue(),
        MatchStatus.FULL: disnake.Color.green(),
        MatchStatus.ONGOING: disnake.Color.red(),
        MatchStatus.FINISHED: disnake.Color.grey(),
        MatchStatus.CANCELLED: disnake.Color.dark_grey()
    }
    
    status_names = {
        MatchStatus.REGISTRATION: "Регистрация",
        MatchStatus.FULL: "Полный",
        MatchStatus.ONGOING: "Идёт",
        MatchStatus.FINISHED: "Завершён",
        MatchStatus.CANCELLED: "Отменён"
    }
    
    mode_names = {
        MatchMode.RANDOM: "Случайный",
        MatchMode.CAPTAINS: "Капитаны"
    }
    
    embed = disnake.Embed(
        title=f"Матч #{match.id}",
        color=status_colors.get(match.status, disnake.Color.default())
    )
    
    host = guild.get_member(match.host_id)
    host_name = host.display_name if host else f"ID: {match.host_id}"
    
    embed.add_field(
        name="Информация",
        value=f"**Хост:** {host_name}\n"
              f"**Режим:** {mode_names.get(match.mode, 'Unknown')}\n"
              f"**Статус:** {status_names.get(match.status, 'Unknown')}",
        inline=True
    )
    
    # Количество игроков
    player_count = len(match.players)
    embed.add_field(
        name="Игроки",
        value=f"**{player_count}/10**",
        inline=True
    )
    
    # Лобби (если есть)
    if match.lobby_name and match.lobby_password:
        embed.add_field(
            name="Лобби",
            value=f"Название: `{match.lobby_name}`\n"
                  f"Пароль: `{match.lobby_password}`",
            inline=False
        )
    
    # Список игроков
    if match.players:
        radiant_players = [p for p in match.players if p.team == "radiant"]
        dire_players = [p for p in match.players if p.team == "dire"]
        
        radiant_text = ""
        for p in radiant_players:
            member = guild.get_member(p.player_id)
            name = member.display_name if member else f"ID: {p.player_id}"
            role = get_role_emoji(p.role.value) + " " + get_role_display_name(p.role.value) if p.role else ""
            radiant_text += f"- {name} {role}\n"
        
        dire_text = ""
        for p in dire_players:
            member = guild.get_member(p.player_id)
            name = member.display_name if member else f"ID: {p.player_id}"
            role = get_role_emoji(p.role.value) + " " + get_role_display_name(p.role.value) if p.role else ""
            dire_text += f"- {name} {role}\n"
        
        if radiant_text:
            embed.add_field(
                name="🟢 Radiant",
                value=radiant_text[:1024],
                inline=True
            )
        
        if dire_text:
            embed.add_field(
                name="🔴 Dire",
                value=dire_text[:1024],
                inline=True
            )
    
    return embed


def create_registration_panel(match: Match, guild: disnake.Guild) -> disnake.Embed:
    """Создание панели регистрации.
    
    Args:
        match: Матч.
        guild: Сервер Discord.
    
    Returns:
        Embed панель.
    """
    embed = disnake.Embed(
        title=f"Регистрация на Матч #{match.id}",
        description="Выберите роль и зарегистрируйтесь!",
        color=disnake.Color.blue()
    )
    
    # Статус регистрации
    player_count = len(match.players)
    embed.add_field(
        name="Игроки",
        value=f"**{player_count}/10**",
        inline=True
    )
    
    # Роли
    role_info = ""
    roles_count = {}
    for p in match.players:
        if p.role:
            role = p.role.value
            roles_count[role] = roles_count.get(role, 0) + 1
    
    for role in ["carry", "mid", "offlane", "support", "hard_support"]:
        count = roles_count.get(role, 0)
        limit = 2
        emoji = get_role_emoji(role)
        name = get_role_display_name(role)
        role_info += f"{emoji} {name}: {count}/{limit}\n"
    
    embed.add_field(
        name="Роли",
        value=role_info,
        inline=True
    )
    
    # Список зарегистрированных
    players_text = ""
    for p in match.players:
        member = guild.get_member(p.player_id)
        name = member.display_name if member else f"ID: {p.player_id}"
        role = get_role_emoji(p.role.value) + " " + get_role_display_name(p.role.value) if p.role else ""
        players_text += f"- {name} {role}\n"
    
    if players_text:
        embed.add_field(
            name="Зарегистрированные",
            value=players_text[:1024],
            inline=False
        )
    
    return embed


def create_match_list_panel(matches: List[Match], guild: disnake.Guild) -> disnake.Embed:
    """Создание панели списка матчей.
    
    Args:
        matches: Список матчей.
        guild: Сервер Discord.
    
    Returns:
        Embed панель.
    """
    embed = disnake.Embed(
        title="Активные матчи",
        color=disnake.Color.blue()
    )
    
    if not matches:
        embed.description = "Нет активных матчей."
        return embed
    
    status_emoji = {
        MatchStatus.REGISTRATION: "🔵",
        MatchStatus.FULL: "🟢",
        MatchStatus.ONGOING: "🔴"
    }
    
    lines = []
    for match in matches:
        emoji = status_emoji.get(match.status, "⚪")
        host = guild.get_member(match.host_id)
        host_name = host.display_name if host else f"ID: {match.host_id}"
        player_count = len(match.players)
        
        line = f"{emoji} **Матч #{match.id}** - Хост: {host_name}\n"
        line += f"   Игроки: {player_count}/10 | Статус: {match.status.value}"
        
        lines.append(line)
    
    embed.description = "\n\n".join(lines)
    
    return embed


def create_host_panel(match: Match, guild: disnake.Guild) -> disnake.Embed:
    """Создание панели управления для хоста.
    
    Args:
        match: Матч.
        guild: Сервер Discord.
    
    Returns:
        Embed панель.
    """
    embed = disnake.Embed(
        title=f"Панель управления - Матч #{match.id}",
        color=disnake.Color.green()
    )
    
    status_names = {
        MatchStatus.REGISTRATION: "Регистрация",
        MatchStatus.FULL: "Полный",
        MatchStatus.ONGOING: "Идёт"
    }
    
    embed.add_field(
        name="Статус",
        value=status_names.get(match.status, "Unknown"),
        inline=True
    )
    
    player_count = len(match.players)
    embed.add_field(
        name="Игроки",
        value=f"{player_count}/10",
        inline=True
    )
    
    if match.lobby_name and match.lobby_password:
        embed.add_field(
            name="Лобби",
            value=f"Название: `{match.lobby_name}`\n"
                  f"Пароль: `{match.lobby_password}`",
            inline=False
        )
    
    # Команды (если есть)
    radiant_players = [p for p in match.players if p.team == "radiant"]
    dire_players = [p for p in match.players if p.team == "dire"]
    
    if radiant_players or dire_players:
        radiant_text = ""
        for p in radiant_players:
            member = guild.get_member(p.player_id)
            name = member.display_name if member else f"ID: {p.player_id}"
            captain = " 👑" if p.is_captain else ""
            radiant_text += f"- {name}{captain}\n"
        
        dire_text = ""
        for p in dire_players:
            member = guild.get_member(p.player_id)
            name = member.display_name if member else f"ID: {p.player_id}"
            captain = " 👑" if p.is_captain else ""
            dire_text += f"- {name}{captain}\n"
        
        if radiant_text:
            embed.add_field(
                name="🟢 Radiant",
                value=radiant_text[:1024],
                inline=True
            )
        
        if dire_text:
            embed.add_field(
                name="🔴 Dire",
                value=dire_text[:1024],
                inline=True
            )
    
    return embed


def create_cancel_confirmation(match: Match) -> disnake.Embed:
    """Создание панели подтверждения отмены.
    
    Args:
        match: Матч.
    
    Returns:
        Embed панель.
    """
    embed = disnake.Embed(
        title=f"Отмена матча #{match.id}",
        description="Вы уверены, что хотите отменить матч?",
        color=disnake.Color.red()
    )
    
    embed.add_field(
        name="Предупреждение",
        value="Все игроки будут удалены из матча, "
               "каналы и роли будут удалены.",
        inline=False
    )
    
    return embed


def create_winner_selection_panel(match: Match) -> disnake.Embed:
    """Создание панели выбора победителя.
    
    Args:
        match: Матч.
    
    Returns:
        Embed панель.
    """
    embed = disnake.Embed(
        title=f"Выбор победителя - Матч #{match.id}",
        description="Выберите команду-победителя",
        color=disnake.Color.gold()
    )
    
    radiant_count = len([p for p in match.players if p.team == "radiant"])
    dire_count = len([p for p in match.players if p.team == "dire"])
    
    embed.add_field(
        name="🟢 Radiant",
        value=f"Игроков: {radiant_count}",
        inline=True
    )
    
    embed.add_field(
        name="🔴 Dire",
        value=f"Игроков: {dire_count}",
        inline=True
    )
    
    return embed
