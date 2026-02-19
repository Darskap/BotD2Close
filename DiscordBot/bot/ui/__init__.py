"""
UI компоненты для бота.
"""
from .buttons import (
    MatchControlButtons,
    RegistrationButtons,
    CaptainPickButtons,
    BanButtons,
    MatchListButtons,
    create_match_control_view
)
from .selects import (
    RoleSelect,
    MatchSelect,
    CaptainSelect,
    StatsSortSelect,
    BanDurationSelect,
    CreateMatchSelect,
    create_role_select_view,
    create_match_select_view,
    create_stats_sort_view,
    create_create_match_view
)
from .panels import (
    create_match_panel,
    create_registration_panel,
    create_match_list_panel,
    create_host_panel,
    create_cancel_confirmation,
    create_winner_selection_panel
)


__all__ = [
    # Buttons
    "MatchControlButtons",
    "RegistrationButtons",
    "CaptainPickButtons",
    "BanButtons",
    "MatchListButtons",
    "create_match_control_view",
    # Selects
    "RoleSelect",
    "MatchSelect",
    "CaptainSelect",
    "StatsSortSelect",
    "BanDurationSelect",
    "CreateMatchSelect",
    "create_role_select_view",
    "create_match_select_view",
    "create_stats_sort_view",
    "create_create_match_view",
    # Panels
    "create_match_panel",
    "create_registration_panel",
    "create_match_list_panel",
    "create_host_panel",
    "create_cancel_confirmation",
    "create_winner_selection_panel"
]
