import os
import logging
import random
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv, find_dotenv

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
