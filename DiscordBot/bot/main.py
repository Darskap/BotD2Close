"""
Главный файл Discord бота для управления матчами Dota 2.
"""
import discord
from discord import app_commands
from discord.ext import commands
import logging
import asyncio

from bot.config import config
from bot.database import init_database, Database
from bot.services import (
    MatchService,
    RegistrationService,
    TeamService,
    StatsService,
    BanService
)
from bot.ui import (
    create_match_panel,
    create_registration_panel,
    create_match_list_panel,
    create_host_panel,
    create_cancel_confirmation,
    create_winner_selection_panel,
    create_match_control_view,
    create_create_match_view
)
from bot.utils.generators import DOTA_ROLES, get_role_display_name, get_role_emoji
from bot.utils.permissions import (
    has_host_role,
    check_host_permissions,
    check_player_can_join,
    send_dm
)


# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DotaMatchBot(commands.Bot):
    """Discord бот для управления матчами Dota 2."""
    
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        
        super().__init__(
            command_prefix="!",
            intents=intents
        )
        
        # Инициализация базы данных
        self.db: Database = init_database("bot.db")
        
        # Инициализация сервисов
        self.match_service = MatchService(self.db, self)
        self.registration_service = RegistrationService(self.db, self)
        self.team_service = TeamService(self.db, self)
        self.stats_service = StatsService(self.db, self)
        self.ban_service = BanService(self.db, self)
        
        logger.info("Бот инициализирован")
    
    async def setup_hook(self):
        """Хук настройки после инициализации бота."""
        # Синхронизация команд
        await self.tree.sync()
        logger.info("Бот готов к работе")
    
    async def close(self):
        """Закрытие бота."""
        self.db.close()
        await super().close()


# Создание экземпляра бота
bot = DotaMatchBot()


# === События ===
@bot.event
async def on_ready():
    """Событие готовности бота."""
    logger.info(f"Бот {bot.user} (ID: {bot.user.id}) запущен и готов к работе!")
    
    # Восстановление активных матчей
    for guild in bot.guilds:
        await bot.match_service.restore_matches(guild)


@bot.event
async def on_guild_join(guild: discord.Guild):
    """Событие присоединения к серверу."""
    logger.info(f"Бот присоединился к серверу: {guild.name} (ID: {guild.id})")


@bot.event
async def on_guild_leave(guild: discord.Guild):
    """Событие покидания сервера."""
    logger.info(f"Бот покинул сервер: {guild.name} (ID: {guild.id})")


# === Команды для управления матчами ===

@bot.tree.command(name="create_match", description="Создать новый матч")
async def create_match(inter: discord.Interaction):
    """Создание нового матча."""
    # Проверка прав хоста
    allowed, error = check_host_permissions(inter.user)
    if not allowed:
        await inter.response.send_message(error, ephemeral=True)
        return
    
    # Проверка наличия активного матча у хоста
    existing_match = bot.match_service.get_host_active_match(inter.user.id)
    if existing_match:
        await inter.response.send_message(
            f"У вас уже есть активный матч #{existing_match.id}!",
            ephemeral=True
        )
        return
    
    # Показываем выбор режима матча
    view = create_create_match_view()
    
    embed = discord.Embed(
        title="Создание матча",
        description="Выберите режим матча:",
        color=discord.Color.blue()
    )
    embed.add_field(
        name="🎲 Случайный режим",
        value="Команды формируются случайно с учётом баланса ролей",
        inline=False
    )
    embed.add_field(
        name="👑 Режим капитанов",
        value="Два капитана по очереди выбирают игроков в свои команды",
        inline=False
    )
    
    await inter.response.send_message(embed=embed, view=view, ephemeral=True)


@bot.tree.command(name="matches", description="Показать список активных матчей")
async def matches(inter: discord.Interaction):
    """Показать список активных матчей."""
    active_matches = bot.match_service.get_active_matches()
    
    if not active_matches:
        await inter.response.send_message(
            "Нет активных матчей.",
            ephemeral=True
        )
        return
    
    embed = create_match_list_panel(active_matches, inter.guild)
    await inter.response.send_message(embed=embed)


@bot.tree.command(name="match", description="Показать информацию о матче")
async def match_info(inter: discord.Interaction, match_id: int):
    """Показать информацию о матче."""
    match = bot.match_service.get_match(match_id)
    
    if not match:
        await inter.response.send_message(
            f"Матч #{match_id} не найден.",
            ephemeral=True
        )
        return
    
    embed = create_match_panel(match, inter.guild)
    await inter.response.send_message(embed=embed)


@bot.tree.command(name="register", description="Зарегистрироваться в матче")
async def register(inter: discord.Interaction, match_id: int, role: str):
    """Регистрация в матче."""
    # Проверка валидности роли
    if role not in DOTA_ROLES:
        await inter.response.send_message(
            f"Неверная роль. Доступные роли: {', '.join(DOTA_ROLES)}",
            ephemeral=True
        )
        return
    
    # Получение матча
    match = bot.match_service.get_match(match_id)
    if not match:
        await inter.response.send_message(
            f"Матч #{match_id} не найден.",
            ephemeral=True
        )
        return
    
    # Регистрация игрока
    success, message = await bot.registration_service.register_player(
        match,
        inter.user,
        role
    )
    
    await inter.response.send_message(message, ephemeral=True)


@bot.tree.command(name="unregister", description="Отменить регистрацию в матче")
async def unregister(inter: discord.Interaction, match_id: int):
    """Отмена регистрации в матче."""
    match = bot.match_service.get_match(match_id)
    
    if not match:
        await inter.response.send_message(
            f"Матч #{match_id} не найден.",
            ephemeral=True
        )
        return
    
    success, message = await bot.registration_service.unregister_player(
        match,
        inter.user
    )
    
    await inter.response.send_message(message, ephemeral=True)


@bot.tree.command(name="start_match", description="Начать матч (только для хоста)")
async def start_match(inter: discord.Interaction, match_id: int):
    """Начало матча."""
    match = bot.match_service.get_match(match_id)
    
    if not match:
        await inter.response.send_message(
            f"Матч #{match_id} не найден.",
            ephemeral=True
        )
        return
    
    # Проверка, что пользователь - хост
    if match.host_id != inter.user.id:
        await inter.response.send_message(
            "Только хост может начать матч.",
            ephemeral=True
        )
        return
    
    # Проверка количества игроков
    if len(match.players) < 10:
        await inter.response.send_message(
            "Для начала матча нужно 10 игроков!",
            ephemeral=True
        )
        return
    
    # Запуск матча
    try:
        match = await bot.match_service.start_match(match, inter.guild)
        
        # Распределение команд (для случайного режима)
        if match.mode.value == "random":
            await bot.team_service.distribute_random_teams(match, inter.guild)
        
        # Отправка лобби игрокам
        for player in match.players:
            member = inter.guild.get_member(player.player_id)
            if member and match.lobby_name and match.lobby_password:
                await send_dm(
                    member,
                    f"**Матч #{match.id} начался!**\n\n"
                    f"Лобби: `{match.lobby_name}`\n"
                    f"Пароль: `{match.lobby_password}`"
                )
        
        # Создание панели управления
        embed = create_host_panel(match, inter.guild)
        view = create_match_control_view(
            match_id=match.id,
            host_id=match.host_id,
            status=match.status.value
        )
        
        await inter.response.send_message(
            embed=embed,
            view=view
        )
        
    except Exception as e:
        logger.error(f"Ошибка при запуске матча: {e}")
        await inter.response.send_message(
            f"Ошибка при запуске матча: {str(e)}",
            ephemeral=True
        )


@bot.tree.command(name="cancel_match", description="Отменить матч (только для хоста)")
async def cancel_match(inter: discord.Interaction, match_id: int):
    """Отмена матча."""
    match = bot.match_service.get_match(match_id)
    
    if not match:
        await inter.response.send_message(
            f"Матч #{match_id} не найден.",
            ephemeral=True
        )
        return
    
    if match.host_id != inter.user.id:
        await inter.response.send_message(
            "Только хост может отменить матч.",
            ephemeral=True
        )
        return
    
    # Подтверждение отмены
    embed = create_cancel_confirmation(match)
    
    class CancelView(discord.ui.View):
        def __init__(self):
            super().__init__()
        
        @discord.ui.button(label="Да, отменить", style=discord.ButtonStyle.danger)
        async def confirm(self, button: discord.ui.Button, interaction: discord.Interaction):
            await bot.match_service.cancel_match(match, inter.guild)
            await bot.match_service.cleanup_match(match, inter.guild)
            
            embed = discord.Embed(
                title=f"Матч #{match_id} отменён",
                description="Все каналы и роли были удалены.",
                color=discord.Color.red()
            )
            await interaction.response.edit_message(embed=embed, view=None)
        
        @discord.ui.button(label="Нет", style=discord.ButtonStyle.secondary)
        async def cancel(self, button: discord.ui.Button, interaction: discord.Interaction):
            await interaction.response.edit_message(
                embed=discord.Embed(
                    title="Отмена отменена",
                    description="Матч продолжается.",
                    color=discord.Color.green()
                ),
                view=None
            )
    
    await inter.response.send_message(embed=embed, view=CancelView(), ephemeral=True)


@bot.tree.command(name="finish_match", description="Завершить матч (только для хоста)")
async def finish_match(inter: discord.Interaction, match_id: int, winner: str):
    """Завершение матча с выбором победителя."""
    match = bot.match_service.get_match(match_id)
    
    if not match:
        await inter.response.send_message(
            f"Матч #{match_id} не найден.",
            ephemeral=True
        )
        return
    
    if match.host_id != inter.user.id:
        await inter.response.send_message(
            "Только хост может завершить матч.",
            ephemeral=True
        )
        return
    
    if winner not in ["radiant", "dire"]:
        await inter.response.send_message(
            "Укажите победителя: radiant или dire",
            ephemeral=True
        )
        return
    
    # Завершение матча
    match = await bot.match_service.finish_match(match, winner)
    
    # Очистка
    await bot.match_service.cleanup_match(match, inter.guild)
    
    # Логирование результата
    embed = discord.Embed(
        title=f"Матч #{match.id} завершён!",
        description=f"Победила команда **{winner.upper()}**",
        color=discord.Color.gold()
    )
    
    radiant_players = [p for p in match.players if p.team == "radiant"]
    dire_players = [p for p in match.players if p.team == "dire"]
    
    radiant_text = ""
    for p in radiant_players:
        member = inter.guild.get_member(p.player_id)
        name = member.display_name if member else f"ID: {p.player_id}"
        radiant_text += f"- {name}\n"
    
    dire_text = ""
    for p in dire_players:
        member = inter.guild.get_member(p.player_id)
        name = member.display_name if member else f"ID: {p.player_id}"
        dire_text += f"- {name}\n"
    
    embed.add_field(name="🟢 Radiant", value=radiant_text, inline=True)
    embed.add_field(name="🔴 Dire", value=dire_text, inline=True)
    
    await inter.response.send_message(embed=embed)
    
    # Отправка в канал логов если настроен
    if config.match_logs_channel_id:
        log_channel = inter.guild.get_channel(config.match_logs_channel_id)
        if log_channel:
            await log_channel.send(embed=embed)


@bot.tree.command(name="distribute_teams", description="Распределить команды случайно")
async def distribute_teams(inter: discord.Interaction, match_id: int):
    """Распределение команд случайно."""
    match = bot.match_service.get_match(match_id)
    
    if not match:
        await inter.response.send_message(
            f"Матч #{match_id} не найден.",
            ephemeral=True
        )
        return
    
    if match.host_id != inter.user.id:
        await inter.response.send_message(
            "Только хост может распределить команды.",
            ephemeral=True
        )
        return
    
    if match.status.value != "ongoing":
        await inter.response.send_message(
            "Матч не идёт.",
            ephemeral=True
        )
        return
    
    # Распределение команд
    radiant, dire = await bot.team_service.distribute_random_teams(match, inter.guild)
    
    embed = discord.Embed(
        title=f"Команды распределены - Матч #{match.id}",
        color=discord.Color.green()
    )
    
    radiant_text = ""
    for p in radiant:
        member = inter.guild.get_member(p.player_id)
        name = member.display_name if member else f"ID: {p.player_id}"
        role = get_role_emoji(p.role.value) + " " + get_role_display_name(p.role.value) if p.role else ""
        radiant_text += f"- {name} {role}\n"
    
    dire_text = ""
    for p in dire:
        member = inter.guild.get_member(p.player_id)
        name = member.display_name if member else f"ID: {p.player_id}"
        role = get_role_emoji(p.role.value) + " " + get_role_display_name(p.role.value) if p.role else ""
        dire_text += f"- {name} {role}\n"
    
    embed.add_field(name="🟢 Radiant", value=radiant_text, inline=True)
    embed.add_field(name="🔴 Dire", value=dire_text, inline=True)
    
    await inter.response.send_message(embed=embed)


# === Команды для статистики ===

@bot.tree.command(name="profile", description="Показать профиль игрока")
async def profile(inter: discord.Interaction, member: discord.Member = None):
    """Показать профиль игрока."""
    if member is None:
        member = inter.user
    
    embed = bot.stats_service.format_stats_embed(member)
    await inter.response.send_message(embed=embed)


@bot.tree.command(name="leaderboard", description="Показать таблицу лидеров")
async def leaderboard(inter: discord.Interaction, sort: str = "wins"):
    """Показать таблицу лидеров."""
    if sort not in ["wins", "winrate"]:
        sort = "wins"
    
    players = bot.stats_service.get_leaderboard(sort_by=sort)
    embed = bot.stats_service.format_leaderboard_embed(
        players,
        inter.guild,
        title=f"Таблица лидеров (по {('победам' if sort == 'wins' else 'винрейту')})"
    )
    
    await inter.response.send_message(embed=embed)


# === Команды для банов ===

@bot.tree.command(name="ban", description="Забанить игрока")
async def ban_player(
    inter: discord.Interaction,
    member: discord.Member,
    ban_type: str,
    reason: str = "",
    duration: int = None
):
    """Бан игрока."""
    # Проверка прав
    allowed, error = check_host_permissions(inter.user)
    if not allowed:
        await inter.response.send_message(error, ephemeral=True)
        return
    
    if ban_type not in ["temporary", "permanent"]:
        await inter.response.send_message(
            "Укажите тип бана: temporary (временный) или permanent (постоянный)",
            ephemeral=True
        )
        return
    
    success, message = await bot.ban_service.ban_player(
        member,
        inter.user,
        ban_type,
        reason,
        duration
    )
    
    await inter.response.send_message(message, ephemeral=True)


@bot.tree.command(name="unban", description="Разбанить игрока")
async def unban_player(inter: discord.Interaction, member: discord.Member):
    """Разбан игрока."""
    allowed, error = check_host_permissions(inter.user)
    if not allowed:
        await inter.response.send_message(error, ephemeral=True)
        return
    
    success, message = await bot.ban_service.unban_player(
        member,
        inter.user
    )
    
    await inter.response.send_message(message, ephemeral=True)


@bot.tree.command(name="bans", description="Показать список банов")
async def bans_list(inter: discord.Interaction):
    """Показать список банов."""
    bans = bot.ban_service.get_all_bans(inter.guild)
    
    embed = discord.Embed(
        title="Список банов",
        color=discord.Color.red()
    )
    
    if not bans:
        embed.description = "Нет забаненных игроков."
    else:
        lines = []
        for ban_info in bans:
            status = "🔴 Активен" if ban_info["is_active"] else "⚪ Истёк"
            lines.append(
                f"**{ban_info['member_name']}** - {ban_info['ban'].ban_type.value} "
                f"({status})\nПричина: {ban_info['ban'].reason or 'Не указана'}"
            )
        
        embed.description = "\n\n".join(lines[:10])
    
    await inter.response.send_message(embed=embed, ephemeral=True)


# === Запуск бота ===

def run_bot():
    """Запуск бота."""
    if not config.token:
        logger.error("Токен бота не найден в конфигурации!")
        return
    
    logger.info("Запуск бота...")
    bot.run(config.token)


if __name__ == "__main__":
    run_bot()
