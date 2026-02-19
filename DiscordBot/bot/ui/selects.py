"""
UI компоненты Select для discord.py
"""
import discord
from discord.ui import Select, View


class RoleSelect(Select):
    """Выбор роли Dota 2."""
    
    def __init__(self, placeholder: str = "Выберите роль"):
        options = [
            discord.SelectOption(label="Carry", emoji="⚔️", value="carry", description="Керри"),
            discord.SelectOption(label="Mid", emoji="🗡️", value="mid", description="Мидер"),
            discord.SelectOption(label="Offlane", emoji="🛡️", value="offlane", description="Оффлейн"),
            discord.SelectOption(label="Support", emoji="✨", value="support", description="Саппорт"),
            discord.SelectOption(label="Hard Support", emoji="💫", value="hard_support", description="Хард саппорт"),
        ]
        super().__init__(placeholder=placeholder, options=options, min_values=1, max_values=1)


class MatchSelect(Select):
    """Выбор матча."""
    
    def __init__(self, matches: list, placeholder: str = "Выберите матч"):
        options = [
            discord.SelectOption(
                label=f"Матч #{m.id}",
                value=str(m.id),
                description=f"{m.mode.value} | {len(m.players)}/10 игроков"
            )
            for m in matches[:25]
        ]
        super().__init__(placeholder=placeholder, options=options, min_values=1, max_values=1)


class CaptainSelect(Select):
    """Выбор капитана."""
    
    def __init__(self, players: list, placeholder: str = "Выберите капитана"):
        options = [
            discord.SelectOption(
                label=p["name"],
                value=str(p["id"])
            )
            for p in players
        ]
        super().__init__(placeholder=placeholder, options=options, min_values=1, max_values=1)


class StatsSortSelect(Select):
    """Выбор сортировки статистики."""
    
    def __init__(self):
        options = [
            discord.SelectOption(label="По победам", value="wins", emoji="🏆"),
            discord.SelectOption(label="По винрейту", value="winrate", emoji="📊"),
        ]
        super().__init__(placeholder="Сортировка", options=options, min_values=1, max_values=1)


class BanDurationSelect(Select):
    """Выбор длительности бана."""
    
    def __init__(self):
        options = [
            discord.SelectOption(label="1 час", value="1"),
            discord.SelectOption(label="24 часа", value="24"),
            discord.SelectOption(label="7 дней", value="168"),
            discord.SelectOption(label="Навсегда", value="permanent"),
        ]
        super().__init__(placeholder="Длительность бана", options=options, min_values=1, max_values=1)


class CreateMatchSelect(Select):
    """Выбор режима матча."""
    
    def __init__(self):
        options = [
            discord.SelectOption(
                label="Случайный режим",
                value="random",
                emoji="🎲",
                description="Команды формируются случайно"
            ),
            discord.SelectOption(
                label="Режим капитанов",
                value="captains",
                emoji="👑",
                description="Капитаны выбирают игроков"
            ),
        ]
        super().__init__(placeholder="Выберите режим матча", options=options, min_values=1, max_values=1)


def create_role_select_view(placeholder: str = "Выберите роль") -> View:
    """Создать View с выбором роли."""
    view = View()
    view.add_item(RoleSelect(placeholder))
    return view


def create_match_select_view(matches: list) -> View:
    """Создать View с выбором матча."""
    if not matches:
        view = View()
        return view
    view = View()
    view.add_item(MatchSelect(matches))
    return view


def create_stats_sort_view() -> View:
    """Создать View с выбором сортировки."""
    view = View()
    view.add_item(StatsSortSelect())
    return view


def create_create_match_view() -> View:
    """Создать View с выбором режима матча."""
    view = View()
    view.add_item(CreateMatchSelect())
    return view
