import os
import sys
import asyncio
import discord
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def test_connection():
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        print("[ERROR] DISCORD_TOKEN is not set in the environment or .env file.")
        sys.exit(1)
        
    print("Initializing Discord Client...")
    intents = discord.Intents.default()
    client = discord.Client(intents=intents)
    
    @client.event
    async def on_ready():
        print(f"[SUCCESS] Connected to Discord Gateway!")
        print(f"Logged in as: {client.user} (ID: {client.user.id})")
        print(f"Latency: {round(client.latency * 1000)}ms")
        await client.close()
        
    try:
        print("Connecting to Discord...")
        await client.start(token)
    except discord.LoginFailure:
        print("[ERROR] Invalid token provided. Please check your DISCORD_TOKEN.")
        sys.exit(1)
    except Exception as e:
        print(f"[ERROR] Failed to connect: {e}")
        sys.exit(1)

if __name__ == "__main__":
    try:
        asyncio.run(test_connection())
    except KeyboardInterrupt:
        print("\nConnection test aborted.")
