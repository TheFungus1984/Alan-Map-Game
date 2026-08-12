import asyncio
import os
import logging
import random
import zoneinfo
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv, find_dotenv
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo  # Python 3.9+
import io
import contextlib
import game_logic
from game_logic import Player, Faction
import db

# Configure logging to see gateway and command events in the console
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("discord_bot")

# Load environment variables from .env file
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# Define the Bot class inheriting from commands.Bot
class DiscordBot(commands.Bot):
    def __init__(self):
        # Intents define what events your bot receives from the Discord Gateway.
        # For basic slash commands, default intents are sufficient.
        # If you need to read message content from text channels, you'd enable message_content intent.
        intents = discord.Intents.default()
        
        # Initialize the bot. command_prefix is required by the base class, 
        # but we can set it to a dummy value since we are using Slash Commands.
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        """
        This hook is called after the bot is logged in but before it connects to the gateway.
        It is the ideal place to register and sync application commands.
        """
        logger.info("Setting up database...")
        db.init_db()
        logger.info("Setting up bot hooks...")
        
        # Sync the command tree globally. 
        # Note: Global sync can take up to an hour to propagate across Discord.
        # For instant sync in a test server during development, you can sync to a specific guild:
        # guild = discord.Object(id=YOUR_TEST_GUILD_ID)
        # self.tree.copy_global_to(guild=guild)
        # await self.tree.sync(guild=guild)
        await self.tree.sync()
        logger.info("Command tree synced globally.")

    async def on_ready(self):
        """
        Triggered when the bot has successfully connected to the gateway and completed the handshake.
        """
        logger.info(f"Logged in as {self.user} (ID: {self.user.id})")
        logger.info("------ Bot is ready! ------")
        if not hasattr(self, 'day_task') or self.day_task.done():
            self.day_task = asyncio.create_task(run_at_5pm())
            logger.info("Started 5 PM EST daily task background loop.")


# Instantiate the bot
bot = DiscordBot()

# --- Slash Commands ---

@bot.tree.command(
    name="ping",
    description="Check the bot's latency and connection status."
)
async def ping(interaction: discord.Interaction):
    """
    A simple command with no inputs.
    """
    latency = round(bot.latency * 1000) # bot.latency is in seconds
    await interaction.response.send_message(f"🏓 Pong! Latency: {latency}ms")

@bot.tree.command(
    name="game_day",
    description="Check the current game day count."
)
async def game_day(interaction: discord.Interaction):
    days = db.track_days()
    await interaction.response.send_message(f"📅 Current game day: Day {days}")

@bot.tree.command(
    name="echo",
    description="Repeats a message back to you."
)
@app_commands.describe(
    message="The text message you want the bot to repeat.",
    ephemeral="If True, only you will see the response."
)
async def echo(interaction: discord.Interaction, message: str, ephemeral: bool = False):
    """
    A command demonstrating how to receive and type-hint inputs (parameters).
    - `message` is a required string.
    - `ephemeral` is an optional boolean (defaults to False).
    """
    # Responding to the interaction. 
    # ephemeral=True makes the message visible only to the user who ran the command.
    await interaction.response.send_message(message, ephemeral=ephemeral)

# --- Player & Faction Methods Slash Commands ---

async def send_response(interaction: discord.Interaction, output: str, fallback_message: str):
    msg = output.strip() if output.strip() else fallback_message
    if len(msg) > 2000:
        msg = msg[:1997] + "..."
    if not interaction.response.is_done():
        await interaction.response.send_message(msg)
    else:
        await interaction.followup.send(msg)

@bot.tree.command(
    name="player_init",
    description="Initialize a new Player instance."
)
@app_commands.describe(
    nation="The nation name for the player",
    territory="Initial territory amount",
    points="Initial points amount",
    bank="Initial bank amount",
    is_in_faction="Whether the player starts in a faction",
    name="Name of the player (defaults to your Discord name)"
)
async def player_init(
    interaction: discord.Interaction,
    nation: str,
    territory: int = 0,
    points: int = 0,
    bank: int = 0,
    is_in_faction: bool = False,
    name: str = None
):
    if name is None:
        name = interaction.user.name
    
    # Check if player already exists
    existing = db.get_player(name)
    if existing:
        await interaction.response.send_message(f"Player '{name}' already exists!", ephemeral=True)
        return
        
    player = Player(
        name=name,
        nation=nation,
        territory=territory,
        points=points,
        bank=bank,
        is_in_faction=is_in_faction
    )
    db.save_player(player)
    await interaction.response.send_message(f"Player '{name}' initialized successfully with nation '{nation}'!")

@bot.tree.command(
    name="point_roll",
    description="Roll for points."
)
@app_commands.describe(
    name="Name of the player (defaults to your Discord name)"
)
async def point_roll(interaction: discord.Interaction, name: str = None):
    if name is None:
        name = interaction.user.name
        
    player = db.get_player(name)
    if not player:
        await interaction.response.send_message(f"Player '{name}' not found. Initialize first with `/player_init`.", ephemeral=True)
        return
        
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        player.point_roll(name)
    output = f.getvalue()
    
    db.save_player(player)
    await send_response(interaction, output, "Rolled for points.")

@bot.tree.command(
    name="bank_points",
    description="Deposit points into the bank."
)
@app_commands.describe(
    banked_points="Amount of points to deposit",
    name="Name of the player (defaults to your Discord name)"
)
async def bank_points(interaction: discord.Interaction, banked_points: int, name: str = None):
    if name is None:
        name = interaction.user.name
        
    player = db.get_player(name)
    if not player:
        await interaction.response.send_message(f"Player '{name}' not found. Initialize first with `/player_init`.", ephemeral=True)
        return
        
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        player.bank_points(name, banked_points)
    output = f.getvalue()
    
    db.save_player(player)
    await send_response(interaction, output, f"Deposited {banked_points} points.")

@bot.tree.command(
    name="withdraw_points",
    description="Withdraw points from the bank."
)
@app_commands.describe(
    withdraw_amount="Amount of points to withdraw",
    name="Name of the player (defaults to your Discord name)"
)
async def withdraw_points(interaction: discord.Interaction, withdraw_amount: int, name: str = None):
    if name is None:
        name = interaction.user.name
        
    player = db.get_player(name)
    if not player:
        await interaction.response.send_message(f"Player '{name}' not found. Initialize first with `/player_init`.", ephemeral=True)
        return
        
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        player.withdraw_points(name, withdraw_amount)
    output = f.getvalue()
    
    db.save_player(player)
    await send_response(interaction, output, f"Withdrew {withdraw_amount} points.")

@bot.tree.command(
    name="info",
    description="Get information about a player."
)
@app_commands.describe(
    name="Name of the player (defaults to your Discord name)"
)
async def info(interaction: discord.Interaction, name: str = None):
    if name is None:
        name = interaction.user.name
        
    player = db.get_player(name)
    if not player:
        await interaction.response.send_message(f"Player '{name}' not found. Initialize first with `/player_init`.", ephemeral=True)
        return
        
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        player.info(name)
    output = f.getvalue()
    
    await send_response(interaction, output, f"Player {name} info.")

@bot.tree.command(
    name="add_territory",
    description="Add new territory using points."
)
@app_commands.describe(
    new_territory="Amount of territory to buy",
    name="Name of the player (defaults to your Discord name)"
)
async def add_territory(interaction: discord.Interaction, new_territory: int, name: str = None):
    if name is None:
        name = interaction.user.name
        
    player = db.get_player(name)
    if not player:
        await interaction.response.send_message(f"Player '{name}' not found. Initialize first with `/player_init`.", ephemeral=True)
        return
        
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        player.add_territory(name, new_territory)
    output = f.getvalue()
    
    db.save_player(player)
    await send_response(interaction, output, f"Added {new_territory} territory.")

@bot.tree.command(
    name="attack_territory",
    description="Attack another player's territory."
)
@app_commands.describe(
    target_player_name="Name of the player to attack",
    new_territory="Amount of territory to conquer",
    name="Name of the attacking player (defaults to your Discord name)"
)
async def attack_territory(
    interaction: discord.Interaction,
    target_player_name: str,
    new_territory: int,
    name: str = None
):
    if name is None:
        name = interaction.user.name
        
    player = db.get_player(name)
    if not player:
        await interaction.response.send_message(f"Player '{name}' not found. Initialize first with `/player_init`.", ephemeral=True)
        return
        
    target = db.get_player(target_player_name)
    if not target:
        await interaction.response.send_message(f"Target player '{target_player_name}' not found.", ephemeral=True)
        return
        
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        player.attack_territory(name, target, new_territory)
    output = f.getvalue()
    
    db.save_player(player)
    db.save_player(target)
    await send_response(interaction, output, "Attack completed.")

@bot.tree.command(
    name="create_faction",
    description="Create a new faction."
)
@app_commands.describe(
    faction_name="Name of the faction to establish",
    name="Name of the player (defaults to your Discord name)"
)
async def create_faction(interaction: discord.Interaction, faction_name: str, name: str = None):
    if name is None:
        name = interaction.user.name
        
    player = db.get_player(name)
    if not player:
        await interaction.response.send_message(f"Player '{name}' not found. Initialize first with `/player_init`.", ephemeral=True)
        return
        
    # Clear and sync global Factions from DB
    game_logic.Factions.clear()
    for f_obj in db.list_factions():
        game_logic.Factions[f_obj.faction_name] = vars(f_obj)
        
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        player.create_faction(name, faction_name)
    output = f.getvalue()
    
    # Sync back the faction first to satisfy foreign key constraints
    faction_data = game_logic.Factions.get(faction_name)
    if faction_data:
        db.save_faction(faction_data)

    db.save_player(player)
        
    await send_response(interaction, output, f"Created faction {faction_name}.")

@bot.tree.command(
    name="join_faction",
    description="Join an existing faction or create it if it doesn't exist."
)
@app_commands.describe(
    faction_name="Name of the faction to join",
    name="Name of the player (defaults to your Discord name)"
)
async def join_faction(interaction: discord.Interaction, faction_name: str, name: str = None):
    if name is None:
        name = interaction.user.name
        
    player = db.get_player(name)
    if not player:
        await interaction.response.send_message(f"Player '{name}' not found. Initialize first with `/player_init`.", ephemeral=True)
        return
        
    # Sync global Factions from DB
    game_logic.Factions.clear()
    for f_obj in db.list_factions():
        game_logic.Factions[f_obj.faction_name] = vars(f_obj)
        
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        player.join_faction(name, faction_name)
    output = f.getvalue()
    
    # Sync back the faction first to satisfy foreign key constraints
    faction_data = game_logic.Factions.get(faction_name)
    if faction_data:
        db.save_faction(faction_data)

    db.save_player(player)
        
    await send_response(interaction, output, f"Joined faction {faction_name}.")

@bot.tree.command(
    name="leave_faction",
    description="Leave a faction."
)
@app_commands.describe(
    faction_name="Name of the faction to leave",
    name="Name of the player (defaults to your Discord name)"
)
async def leave_faction(interaction: discord.Interaction, faction_name: str, name: str = None):
    if name is None:
        name = interaction.user.name
        
    player = db.get_player(name)
    if not player:
        await interaction.response.send_message(f"Player '{name}' not found. Initialize first with `/player_init`.", ephemeral=True)
        return
        
    # Sync global Factions from DB
    game_logic.Factions.clear()
    for f_obj in db.list_factions():
        game_logic.Factions[f_obj.faction_name] = vars(f_obj)
        
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        player.leave_faction(name, faction_name)
    output = f.getvalue()
    
    # Sync back the faction first to satisfy foreign key constraints
    faction_data = game_logic.Factions.get(faction_name)
    if faction_data:
        db.save_faction(faction_data)

    db.save_player(player)
        
    await send_response(interaction, output, f"Left faction {faction_name}.")

@bot.tree.command(
    name="faction_init",
    description="Initialize a new Faction instance."
)
@app_commands.describe(
    faction_name="The name of the faction",
    faction_size="Initial size of the faction",
    faction_bank="Initial bank balance of the faction"
)
async def faction_init(
    interaction: discord.Interaction,
    faction_name: str,
    faction_size: int = 1,
    faction_bank: int = 0
):
    # Check if faction already exists
    existing = db.get_faction(faction_name)
    if existing:
        await interaction.response.send_message(f"Faction '{faction_name}' already exists!", ephemeral=True)
        return
        
    faction = Faction(
        faction_size=faction_size,
        faction_name=faction_name,
        faction_bank=faction_bank
    )
    db.save_faction(faction)
    await interaction.response.send_message(f"Faction '{faction_name}' initialized successfully!")

@bot.tree.command(
    name="help",
    description="Show help information about the game commands."
)
@app_commands.describe(
    name="Name of the player (defaults to your Discord name)"
)
async def help_command(interaction: discord.Interaction, name: str = None):
    if name is None:
        name = interaction.user.name
        
    player = db.get_player(name)
    if not player:
        # Create a temporary player just to call the help method (do not save to DB)
        player = Player(name=name, nation="Help", territory=0, points=0, bank=0, is_in_faction=False)
        
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        player.help()
    output = f.getvalue()
    
    await send_response(interaction, output, "Help info.")

try:
    EST = zoneinfo.ZoneInfo("America/New_York")
except zoneinfo.ZoneInfoNotFoundError:
    # Fallback for Windows environments missing the 'tzdata' package
    from datetime import timezone
    EST = timezone(timedelta(hours=-5))

async def day_tasks():
    for player in db.list_players():
        player.has_rolled = False
        db.save_player(player)
    db.increment_days()

async def run_at_5pm():
    while True:
        now = datetime.now(EST)
        target_time = now.replace(hour=17, minute=0, second=0, microsecond=0)
        if now >= target_time:
            target_time += timedelta(days=1)
        wait_seconds = (target_time - now).total_seconds()
        await asyncio.sleep(wait_seconds)
        db.track_days()
        await day_tasks()
        
        


# --- Error Handling ---

@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    """
    Global error handler for slash commands.
    """
    logger.error(f"Error in command: {error}", exc_info=error)
    if not interaction.response.is_done():
        await interaction.response.send_message(
            "An error occurred while executing this command.", 
            ephemeral=True
        )

if __name__ == "__main__":
    if not TOKEN:
        logger.critical("DISCORD_TOKEN not found in environment variables or .env file!")
        print("\n[ERROR] Please set your DISCORD_TOKEN in the .env file before running the bot.\n")
    else:
        # Start the bot. This is a blocking call that runs the async event loop under the hood.
        bot.run(TOKEN)
