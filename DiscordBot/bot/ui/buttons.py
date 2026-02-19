"""
Кнопки для UI бота.
"""
import disnake
from disnake.ui import Button, View
from typing import Optional, Callable


class MatchControlButtons(View):
    """Кнопки управления матчем."""
    
    def __init__(
        self,
        match_id: int,
        host_id: int,
        status: str,
        on_start: Optional[Callable] = None,
        on_cancel: Optional[Callable] = None,
        on_finish: Optional[Callable] = None,
        on_distribute: Optional[Callable] = None,
        **kwargs
    ):
        super().__init__(**kwargs)
        self.match_id = match_id
        self.host_id = host_id
        self.on_start = on_start
        self.on_cancel = on_cancel
        self.on_finish = on_finish
        self.on_distribute = on_distribute
        
        # Добавляем кнопки в зависимости от статуса
        if status == "registration" or status == "full":
            self.add_item(Button(
                label="Начать матч",
                style=disnake.ButtonStyle.green,
                custom_id=f"match_start_{match_id}"
            ))
            self.add_item(Button(
                label="Отменить",
                style=disnake.ButtonStyle.red,
                custom_id=f"match_cancel_{match_id}"
            ))
        
        elif status == "ongoing":
            self.add_item(Button(
                label="Завершить Radiant",
                style=disnake.ButtonStyle.green,
                custom_id=f"match_winner_radiant_{match_id}"
            ))
            self.add_item(Button(
                label="Завершить Dire",
                style=disnake.ButtonStyle.red,
                custom_id=f"match_winner_dire_{match_id}"
            ))
            self.add_item(Button(
                label="Распределить команды",
                style=disnake.ButtonStyle.blurple,
                custom_id=f"match_distribute_{match_id}"
            ))


class RegistrationButtons(View):
    """Кнопки регистрации."""
    
    def __init__(
        self,
        match_id: int,
        role: str,
        is_registered: bool = False,
        **kwargs
    ):
        super().__init__(**kwargs)
        self.match_id = match_id
        self.role = role
        
        if is_registered:
            self.add_item(Button(
                label="Отменить регистрацию",
                style=disnake.ButtonStyle.red,
                custom_id=f"register_cancel_{match_id}_{role}"
            ))
        else:
            self.add_item(Button(
                label="Зарегистрироваться",
                style=disnake.ButtonStyle.green,
                custom_id=f"register_{match_id}_{role}"
            ))


class CaptainPickButtons(View):
    """Кнопки для выбора капитанов (режим капитанов)."""
    
    def __init__(
        self,
        match_id: int,
        available_players: list,
        on_pick: Optional[Callable] = None,
        **kwargs
    ):
        super().__init__(**kwargs)
        self.match_id = match_id
        self.available_players = available_players
        self.on_pick = on_pick


class BanButtons(View):
    """Кнопки для управления банами."""
    
    def __init__(
        self,
        user_id: int,
        on_ban_temp: Optional[Callable] = None,
        on_ban_perm: Optional[Callable] = None,
        on_unban: Optional[Callable] = None,
        **kwargs
    ):
        super().__init__(**kwargs)
        self.user_id = user_id
        
        if on_ban_temp:
            self.add_item(Button(
                label="Временный бан",
                style=disnake.ButtonStyle.red,
                custom_id=f"ban_temp_{user_id}"
            ))
        
        if on_ban_perm:
            self.add_item(Button(
                label="Постоянный бан",
                style=disnake.ButtonStyle.red,
                custom_id=f"ban_perm_{user_id}"
            ))
        
        if on_unban:
            self.add_item(Button(
                label="Разбанить",
                style=disnake.ButtonStyle.green,
                custom_id=f"unban_{user_id}"
            ))


class MatchListButtons(View):
    """Кнопки для списка матчей."""
    
    def __init__(
        self,
        matches: list,
        on_select: Optional[Callable] = None,
        **kwargs
    ):
        super().__init__(**kwargs)
        self.matches = matches
        self.on_select = on_select


def create_match_control_view(
    match_id: int,
    host_id: int,
    status: str,
    match_mode: str = "random"
) -> MatchControlButtons:
    """Создание представления с кнопками управления матчем.
    
    Args:
        match_id: ID матча.
        host_id: ID хоста.
        status: Статус матча.
        match_mode: Режим матча.
    
    Returns:
        View с кнопками.
    """
    return MatchControlButtons(
        match_id=match_id,
        host_id=host_id,
        status=status
    )
