# Discord Bot Framework (Python & discord.py)

This is a basic asynchronous Discord bot framework built using the `discord.py` library. It implements modern Slash Commands (`app_commands`) and showcases how to handle user inputs.

## 📁 Project Structure

*   [bot.py](file:///C:/Users/mobil/alan-code/Alan%20Map%20Game/bot.py) — The main bot application containing connection logic, event listeners, and slash commands.
*   [requirements.txt](file:///C:/Users/mobil/alan-code/Alan%20Map%20Game/requirements.txt) — Dependency list (`discord.py` and `python-dotenv`).
*   [.env](file:///C:/Users/mobil/alan-code/Alan%20Map%20Game/.env) — Configuration file to store your private bot token.

---

## Setup Instructions

### 1. Create a Discord Bot Application
1. Go to the [Discord Developer Portal](https://discord.com/developers/applications).
2. Click **New Application** in the top right, name it, and click **Create**.
3. In the left sidebar, navigate to **Bot**.
4. Click **Reset Token** (or **Copy** if it's already generated) to get your bot token.
5. Save this token! You will need it in the next step.

### 2. Configure Environment Variables
1. Open the [.env](file:///C:/Users/mobil/alan-code/Alan%20Map%20Game/.env) file.
2. Paste your bot token:
   ```env
   DISCORD_TOKEN=MTIzNDU2Nzg5MDEyMzQ1Njc4.GxxXxx.your_actual_token_here
   ```

### 3. Invite the Bot to Your Server
1. In the Developer Portal, go to **OAuth2** -> **URL Generator** in the left sidebar.
2. Under **Scopes**, select:
   *   `bot`
   *   `applications.commands` (required for Slash Commands to work)
3. Under **Bot Permissions**, select:
   *   `Send Messages`
   *   `Use Slash Commands`
4. Copy the generated URL at the bottom of the page and paste it into your browser.
5. Select your Discord server and authorize the bot.

---

## 💻 Running the Bot

### 1. Install Dependencies
Make sure you have Python 3.8+ installed. In your terminal, run:
```bash
pip install -r requirements.txt
```

### 2. Start the Bot
Run the bot script:
```bash
python bot.py
```

---

## 🛠️ Implemented Commands

Once the bot is online, you can use the following commands in your Discord server:

1.  `/ping` — Checks the bot's latency.
2.  `/echo <message> [ephemeral]` — Repeats a message back to you. Demonstrates how to pass inputs (parameters) to a command.
    *   `message` (required string): The text to repeat.
    *   `ephemeral` (optional boolean, default False): If set to `True`, only you will see the bot's response.
