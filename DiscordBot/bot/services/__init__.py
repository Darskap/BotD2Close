"""
Сервисы для бота.
"""
from .match_service import MatchService
from .registration_service import RegistrationService
from .team_service import TeamService
from .stats_service import StatsService
from .ban_service import BanService


__all__ = [
    "MatchService",
    "RegistrationService", 
    "TeamService",
    "StatsService",
    "BanService"
]
