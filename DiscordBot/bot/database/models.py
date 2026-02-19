"""
Модели базы данных для бота управления матчами Dota 2.
"""
from datetime import datetime
from enum import Enum
from typing import Optional, List
import sqlite3
from dataclasses import dataclass, field
import json


class MatchStatus(Enum):
    """Статус матча."""
    REGISTRATION = "registration"
    FULL = "full"
    ONGOING = "ongoing"
    FINISHED = "finished"
    CANCELLED = "cancelled"


class MatchMode(Enum):
    """Режим матча."""
    RANDOM = "random"
    CAPTAINS = "captains"


class Role(Enum):
    """Роли в Dota 2."""
    CARRY = "carry"
    MID = "mid"
    OFFLANE = "offlane"
    SUPPORT = "support"
    HARD_SUPPORT = "hard_support"


class BanType(Enum):
    """Тип бана."""
    TEMPORARY = "temporary"
    PERMANENT = "permanent"


@dataclass
class Player:
    """Игрок."""
    id: int
    discord_id: int
    games_played: int = 0
    wins: int = 0
    losses: int = 0
    carry_games: int = 0
    mid_games: int = 0
    offlane_games: int = 0
    support_games: int = 0
    hard_support_games: int = 0
    
    @property
    def winrate(self) -> float:
        if self.games_played == 0:
            return 0.0
        return (self.wins / self.games_played) * 100


@dataclass
class Ban:
    """Бан игрока."""
    id: int
    player_id: int
    host_id: int
    ban_type: BanType
    reason: str
    created_at: datetime
    expires_at: Optional[datetime] = None


@dataclass
class MatchPlayer:
    """Игрок в матче."""
    id: int
    match_id: int
    player_id: int
    role: Optional[Role] = None
    team: Optional[str] = None  # "radiant" or "dire"
    is_captain: bool = False


@dataclass
class Match:
    """Матч."""
    id: int
    host_id: int
    mode: MatchMode
    status: MatchStatus
    lobby_name: Optional[str] = None
    lobby_password: Optional[str] = None
    radiant_role_id: Optional[int] = None
    dire_role_id: Optional[int] = None
    category_id: Optional[int] = None
    radiant_text_id: Optional[int] = None
    radiant_voice_id: Optional[int] = None
    dire_text_id: Optional[int] = None
    dire_voice_id: Optional[int] = None
    match_general_id: Optional[int] = None
    winner: Optional[str] = None
    created_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    players: List[MatchPlayer] = field(default_factory=list)


class Database:
    """Класс для работы с базой данных SQLite."""
    
    def __init__(self, db_path: str = "bot.db"):
        self.db_path = db_path
        self._connection: Optional[sqlite3.Connection] = None
    
    @property
    def connection(self) -> sqlite3.Connection:
        if self._connection is None:
            self._connection = sqlite3.connect(self.db_path)
            self._connection.row_factory = sqlite3.Row
        return self._connection
    
    def close(self):
        """Закрытие соединения с БД."""
        if self._connection:
            self._connection.close()
            self._connection = None
    
    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Выполнение запроса."""
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        self.connection.commit()
        return cursor
    
    def execute_many(self, query: str, params: list) -> sqlite3.Cursor:
        """Выполнение many запроса."""
        cursor = self.connection.cursor()
        cursor.executemany(query, params)
        self.connection.commit()
        return cursor
    
    def fetchone(self, query: str, params: tuple = ()) -> Optional[sqlite3.Row]:
        """Получение одной строки."""
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        return cursor.fetchone()
    
    def fetchall(self, query: str, params: tuple = ()) -> list:
        """Получение всех строк."""
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()
    
    def create_tables(self):
        """Создание всех таблиц."""
        # Таблица счётчика ID матчей
        self.execute("""
            CREATE TABLE IF NOT EXISTS match_counter (
                id INTEGER PRIMARY KEY,
                current_id INTEGER DEFAULT 0
            )
        """)
        
        # Инициализация счётчика, если не существует
        if self.fetchone("SELECT * FROM match_counter WHERE id = 1") is None:
            self.execute("INSERT INTO match_counter (id, current_id) VALUES (1, 0)")
        
        # Таблица игроков
        self.execute("""
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                discord_id INTEGER UNIQUE NOT NULL,
                games_played INTEGER DEFAULT 0,
                wins INTEGER DEFAULT 0,
                losses INTEGER DEFAULT 0,
                carry_games INTEGER DEFAULT 0,
                mid_games INTEGER DEFAULT 0,
                offlane_games INTEGER DEFAULT 0,
                support_games INTEGER DEFAULT 0,
                hard_support_games INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Таблица матчей
        self.execute("""
            CREATE TABLE IF NOT EXISTS matches (
                id INTEGER PRIMARY KEY,
                host_id INTEGER NOT NULL,
                mode TEXT NOT NULL,
                status TEXT NOT NULL,
                lobby_name TEXT,
                lobby_password TEXT,
                radiant_role_id INTEGER,
                dire_role_id INTEGER,
                category_id INTEGER,
                radiant_text_id INTEGER,
                radiant_voice_id INTEGER,
                dire_text_id INTEGER,
                dire_voice_id INTEGER,
                match_general_id INTEGER,
                winner TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                started_at TIMESTAMP,
                finished_at TIMESTAMP
            )
        """)
        
        # Таблица игроков в матче
        self.execute("""
            CREATE TABLE IF NOT EXISTS match_players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                match_id INTEGER NOT NULL,
                player_id INTEGER NOT NULL,
                role TEXT,
                team TEXT,
                is_captain INTEGER DEFAULT 0,
                FOREIGN KEY (match_id) REFERENCES matches(id),
                FOREIGN KEY (player_id) REFERENCES players(id),
                UNIQUE(match_id, player_id)
            )
        """)
        
        # Таблица банов
        self.execute("""
            CREATE TABLE IF NOT EXISTS bans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_id INTEGER NOT NULL,
                host_id INTEGER NOT NULL,
                ban_type TEXT NOT NULL,
                reason TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP,
                FOREIGN KEY (player_id) REFERENCES players(id)
            )
        """)
        
        # Таблица истории матчей
        self.execute("""
            CREATE TABLE IF NOT EXISTS match_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                match_id INTEGER NOT NULL,
                radiant_players TEXT,
                dire_players TEXT,
                winner TEXT,
                played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (match_id) REFERENCES matches(id)
            )
        """)
    
    def get_next_match_id(self) -> int:
        """Получение следующего ID матча."""
        cursor = self.execute(
            "UPDATE match_counter SET current_id = current_id + 1 WHERE id = 1"
        )
        result = self.fetchone("SELECT current_id FROM match_counter WHERE id = 1")
        return result["current_id"]
    
    # === Методы для работы с игроками ===
    
    def get_or_create_player(self, discord_id: int) -> Player:
        """Получение или создание игрока."""
        player = self.fetchone(
            "SELECT * FROM players WHERE discord_id = ?",
            (discord_id,)
        )
        
        if player is None:
            self.execute(
                "INSERT INTO players (discord_id) VALUES (?)",
                (discord_id,)
            )
            player = self.fetchone(
                "SELECT * FROM players WHERE discord_id = ?",
                (discord_id,)
            )
        
        return Player(
            id=player["id"],
            discord_id=player["discord_id"],
            games_played=player["games_played"],
            wins=player["wins"],
            losses=player["losses"],
            carry_games=player["carry_games"],
            mid_games=player["mid_games"],
            offlane_games=player["offlane_games"],
            support_games=player["support_games"],
            hard_support_games=player["hard_support_games"]
        )
    
    def update_player_stats(self, player_id: int, won: bool, role: str):
        """Обновление статистики игрока."""
        updates = ["games_played = games_played + 1"]
        
        if won:
            updates.append("wins = wins + 1")
        else:
            updates.append("losses = losses + 1")
        
        role_field_map = {
            "carry": "carry_games",
            "mid": "mid_games",
            "offlane": "offlane_games",
            "support": "support_games",
            "hard_support": "hard_support_games"
        }
        
        if role in role_field_map:
            updates.append(f"{role_field_map[role]} = {role_field_map[role]} + 1")
        
        query = f"UPDATE players SET {', '.join(updates)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
        self.execute(query, (player_id,))
    
    def get_player_by_discord(self, discord_id: int) -> Optional[Player]:
        """Получение игрока по Discord ID."""
        player = self.fetchone(
            "SELECT * FROM players WHERE discord_id = ?",
            (discord_id,)
        )
        
        if player is None:
            return None
        
        return Player(
            id=player["id"],
            discord_id=player["discord_id"],
            games_played=player["games_played"],
            wins=player["wins"],
            losses=player["losses"],
            carry_games=player["carry_games"],
            mid_games=player["mid_games"],
            offlane_games=player["offlane_games"],
            support_games=player["support_games"],
            hard_support_games=player["hard_support_games"]
        )
    
    def get_all_players(self) -> List[Player]:
        """Получение всех игроков."""
        players = self.fetchall("SELECT * FROM players ORDER BY wins DESC")
        return [
            Player(
                id=p["id"],
                discord_id=p["discord_id"],
                games_played=p["games_played"],
                wins=p["wins"],
                losses=p["losses"],
                carry_games=p["carry_games"],
                mid_games=p["mid_games"],
                offlane_games=p["offlane_games"],
                support_games=p["support_games"],
                hard_support_games=p["hard_support_games"]
            )
            for p in players
        ]
    
    # === Методы для работы с матчами ===
    
    def create_match(self, host_id: int, mode: str) -> Match:
        """Создание матча."""
        match_id = self.get_next_match_id()
        
        self.execute(
            """INSERT INTO matches (id, host_id, mode, status) 
               VALUES (?, ?, ?, ?)""",
            (match_id, host_id, mode, MatchStatus.REGISTRATION.value)
        )
        
        return Match(
            id=match_id,
            host_id=host_id,
            mode=MatchMode(mode),
            status=MatchStatus.REGISTRATION
        )
    
    def get_match(self, match_id: int) -> Optional[Match]:
        """Получение матча по ID."""
        match = self.fetchone(
            "SELECT * FROM matches WHERE id = ?",
            (match_id,)
        )
        
        if match is None:
            return None
        
        players = self.get_match_players(match_id)
        
        return Match(
            id=match["id"],
            host_id=match["host_id"],
            mode=MatchMode(match["mode"]),
            status=MatchStatus(match["status"]),
            lobby_name=match["lobby_name"],
            lobby_password=match["lobby_password"],
            radiant_role_id=match["radiant_role_id"],
            dire_role_id=match["dire_role_id"],
            category_id=match["category_id"],
            radiant_text_id=match["radiant_text_id"],
            radiant_voice_id=match["radiant_voice_id"],
            dire_text_id=match["dire_text_id"],
            dire_voice_id=match["dire_voice_id"],
            match_general_id=match["match_general_id"],
            winner=match["winner"],
            created_at=match["created_at"],
            started_at=match["started_at"],
            finished_at=match["finished_at"],
            players=players
        )
    
    def get_active_matches(self) -> List[Match]:
        """Получение активных матчей."""
        matches = self.fetchall(
            """SELECT * FROM matches 
               WHERE status IN (?, ?, ?) 
               ORDER BY created_at DESC""",
            (
                MatchStatus.REGISTRATION.value,
                MatchStatus.FULL.value,
                MatchStatus.ONGOING.value
            )
        )
        
        result = []
        for m in matches:
            players = self.get_match_players(m["id"])
            result.append(Match(
                id=m["id"],
                host_id=m["host_id"],
                mode=MatchMode(m["mode"]),
                status=MatchStatus(m["status"]),
                lobby_name=m["lobby_name"],
                lobby_password=m["lobby_password"],
                radiant_role_id=m["radiant_role_id"],
                dire_role_id=m["dire_role_id"],
                category_id=m["category_id"],
                radiant_text_id=m["radiant_text_id"],
                radiant_voice_id=m["radiant_voice_id"],
                dire_text_id=m["dire_text_id"],
                dire_voice_id=m["dire_voice_id"],
                match_general_id=m["match_general_id"],
                winner=m["winner"],
                created_at=m["created_at"],
                started_at=m["started_at"],
                finished_at=m["finished_at"],
                players=players
            ))
        
        return result
    
    def get_host_active_match(self, host_id: int) -> Optional[Match]:
        """Получение активного матча хоста."""
        match = self.fetchone(
            """SELECT * FROM matches 
               WHERE host_id = ? AND status IN (?, ?, ?)""",
            (
                host_id,
                MatchStatus.REGISTRATION.value,
                MatchStatus.FULL.value,
                MatchStatus.ONGOING.value
            )
        )
        
        if match is None:
            return None
        
        players = self.get_match_players(match["id"])
        
        return Match(
            id=match["id"],
            host_id=match["host_id"],
            mode=MatchMode(match["mode"]),
            status=MatchStatus(match["status"]),
            lobby_name=match["lobby_name"],
            lobby_password=match["lobby_password"],
            radiant_role_id=match["radiant_role_id"],
            dire_role_id=match["dire_role_id"],
            category_id=match["category_id"],
            radiant_text_id=match["radiant_text_id"],
            radiant_voice_id=match["radiant_voice_id"],
            dire_text_id=match["dire_text_id"],
            dire_voice_id=match["dire_voice_id"],
            match_general_id=match["match_general_id"],
            winner=match["winner"],
            created_at=match["created_at"],
            started_at=match["started_at"],
            finished_at=match["finished_at"],
            players=players
        )
    
    def update_match(self, match_id: int, **kwargs):
        """Обновление данных матча."""
        if not kwargs:
            return
        
        set_clause = ", ".join(f"{k} = ?" for k in kwargs.keys())
        values = list(kwargs.values())
        values.append(match_id)
        
        self.execute(
            f"UPDATE matches SET {set_clause} WHERE id = ?",
            tuple(values)
        )
    
    def delete_match(self, match_id: int):
        """Удаление матча."""
        self.execute("DELETE FROM match_players WHERE match_id = ?", (match_id,))
        self.execute("DELETE FROM matches WHERE id = ?", (match_id,))
    
    # === Методы для работы с игроками в матче ===
    
    def add_player_to_match(self, match_id: int, player_id: int, role: str = None) -> MatchPlayer:
        """Добавление игрока в матч."""
        self.execute(
            """INSERT INTO match_players (match_id, player_id, role) 
               VALUES (?, ?, ?)""",
            (match_id, player_id, role)
        )
        
        mp = self.fetchone(
            "SELECT * FROM match_players WHERE match_id = ? AND player_id = ?",
            (match_id, player_id)
        )
        
        return MatchPlayer(
            id=mp["id"],
            match_id=mp["match_id"],
            player_id=mp["player_id"],
            role=Role(mp["role"]) if mp["role"] else None,
            team=mp["team"],
            is_captain=bool(mp["is_captain"])
        )
    
    def remove_player_from_match(self, match_id: int, player_id: int):
        """Удаление игрока из матча."""
        self.execute(
            "DELETE FROM match_players WHERE match_id = ? AND player_id = ?",
            (match_id, player_id)
        )
    
    def get_match_players(self, match_id: int) -> List[MatchPlayer]:
        """Получение списка игроков матча."""
        players = self.fetchall(
            "SELECT * FROM match_players WHERE match_id = ?",
            (match_id,)
        )
        
        return [
            MatchPlayer(
                id=p["id"],
                match_id=p["match_id"],
                player_id=p["player_id"],
                role=Role(p["role"]) if p["role"] else None,
                team=p["team"],
                is_captain=bool(p["is_captain"])
            )
            for p in players
        ]
    
    def get_player_in_match(self, match_id: int, player_id: int) -> Optional[MatchPlayer]:
        """Получение игрока в матче."""
        mp = self.fetchone(
            "SELECT * FROM match_players WHERE match_id = ? AND player_id = ?",
            (match_id, player_id)
        )
        
        if mp is None:
            return None
        
        return MatchPlayer(
            id=mp["id"],
            match_id=mp["match_id"],
            player_id=mp["player_id"],
            role=Role(mp["role"]) if mp["role"] else None,
            team=mp["team"],
            is_captain=bool(mp["is_captain"])
        )
    
    def update_match_player(self, match_id: int, player_id: int, **kwargs):
        """Обновление данных игрока в матче."""
        if not kwargs:
            return
        
        set_clause = ", ".join(f"{k} = ?" for k in kwargs.keys())
        values = list(kwargs.values())
        values.extend([match_id, player_id])
        
        self.execute(
            f"UPDATE match_players SET {set_clause} WHERE match_id = ? AND player_id = ?",
            tuple(values)
        )
    
    def get_match_player_count(self, match_id: int) -> int:
        """Получение количества игроков в матче."""
        result = self.fetchone(
            "SELECT COUNT(*) as count FROM match_players WHERE match_id = ?",
            (match_id,)
        )
        return result["count"]
    
    def get_players_by_role(self, match_id: int, role: str) -> List[MatchPlayer]:
        """Получение игроков определённой роли."""
        players = self.fetchall(
            "SELECT * FROM match_players WHERE match_id = ? AND role = ?",
            (match_id, role)
        )
        
        return [
            MatchPlayer(
                id=p["id"],
                match_id=p["match_id"],
                player_id=p["player_id"],
                role=Role(p["role"]) if p["role"] else None,
                team=p["team"],
                is_captain=bool(p["is_captain"])
            )
            for p in players
        ]
    
    # === Методы для работы с банами ===
    
    def add_ban(self, player_id: int, host_id: int, ban_type: str, reason: str, expires_at: str = None) -> Ban:
        """Добавление бана."""
        self.execute(
            """INSERT INTO bans (player_id, host_id, ban_type, reason, expires_at) 
               VALUES (?, ?, ?, ?, ?)""",
            (player_id, host_id, ban_type, reason, expires_at)
        )
        
        ban = self.fetchone(
            "SELECT * FROM bans WHERE player_id = ? ORDER BY created_at DESC LIMIT 1",
            (player_id,)
        )
        
        return Ban(
            id=ban["id"],
            player_id=ban["player_id"],
            host_id=ban["host_id"],
            ban_type=BanType(ban["ban_type"]),
            reason=ban["reason"],
            created_at=ban["created_at"],
            expires_at=ban["expires_at"]
        )
    
    def remove_ban(self, ban_id: int):
        """Удаление бана."""
        self.execute("DELETE FROM bans WHERE id = ?", (ban_id,))
    
    def get_active_bans(self, player_id: int) -> List[Ban]:
        """Получение активных банов игрока."""
        bans = self.fetchall(
            """SELECT * FROM bans 
               WHERE player_id = ? 
               AND (expires_at IS NULL OR expires_at > datetime('now'))
               ORDER BY created_at DESC""",
            (player_id,)
        )
        
        return [
            Ban(
                id=b["id"],
                player_id=b["player_id"],
                host_id=b["host_id"],
                ban_type=BanType(b["ban_type"]),
                reason=b["reason"],
                created_at=b["created_at"],
                expires_at=b["expires_at"]
            )
            for b in bans
        ]
    
    def is_banned(self, player_id: int) -> bool:
        """Проверка, забанен ли игрок."""
        ban = self.fetchone(
            """SELECT * FROM bans 
               WHERE player_id = ? 
               AND (expires_at IS NULL OR expires_at > datetime('now'))
               LIMIT 1""",
            (player_id,)
        )
        return ban is not None
    
    def get_all_bans(self) -> List[Ban]:
        """Получение всех банов."""
        bans = self.fetchall("SELECT * FROM bans ORDER BY created_at DESC")
        
        return [
            Ban(
                id=b["id"],
                player_id=b["player_id"],
                host_id=b["host_id"],
                ban_type=BanType(b["ban_type"]),
                reason=b["reason"],
                created_at=b["created_at"],
                expires_at=b["expires_at"]
            )
            for b in bans
        ]
