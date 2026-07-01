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
class Player:
    def __init__(self, name, nation, territory, points, bank):
        self.name = name
        self.nation = nation
        self.territory = territory
        self.points = points
        self.bank = bank
    def point_roll(self, name):
        roll = random.randint(1, 10000)
        repeating_digits = 0
        print("Your roll was: "+ str(roll))
        if roll >=1 and roll < 3000:
            self.points += 5
        if roll >= 3000 and roll < 6000:
            self.points += 10
        if roll >= 6000 and roll < 9000:
            self.points += 15
        if roll >= 9000 and roll < 10000:
            self.points += 20
        if roll == 10000:
            self.points += 50
        while roll % 10 == (roll // 10) % 10:
            repeating_digits += 1
            roll //= 10
        if repeating_digits >= 2:
            self.points += 10
        if repeating_digits >= 3:
            self.points += 20
        if repeating_digits >= 4:
            self.points += 50
        print("You have received "+str(self.points)+" points")
    def bank_points(self, name,banked_points):
        if banked_points <= self.points:
            self.bank += banked_points
            self.points -= banked_points
            print("You now have "+str(self.bank)+" points in the bank and "+str(self.points)+" points on hand")
        else:
            print("not enough points to bank")
    def withdraw_points(self, name, withdraw_amount):
        if withdraw_amount <= self.bank:
            self.bank -= withdraw_amount
            self.points += withdraw_amount
            print("You now have "+str(self.bank)+" points in the bank and "+str(self.points)+" points on hand")
        else:
            print("not enough points in bank to withdraw")
    def info(self, name):
        print("Nation: "+self.nation)
        print("Territory: "+self.territory)
        print("Points: "+str(self.points))
        print("Bank: "+str(self.bank))
    def add_territory(self, name, new_territory):
        if new_territory <= self.points:
            self.points -= new_territory
            self.territory += new_territory
            print("Claimed : "+new_territory+" new territory.  You now have "+str(self.territory)+" territory and "+str(self.points)+" points on hand")
        else:
            print("not enough points to claim territories")
    def attack_territory(self, name, target_player, new_territory):
        if new_territory <= self.points/2:
            self.points -= new_territory*2
            self.territory += new_territory
            target_player.territory -= new_territory
            print("Claimed : "+new_territory+" new territory.  You now have "+str(self.territory)+" territory and "+str(self.points)+" points on hand")
            print("The target player now has "+str(target_player.territory)+" territory")
        else:
            print("not enough points to attack territories")
    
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
