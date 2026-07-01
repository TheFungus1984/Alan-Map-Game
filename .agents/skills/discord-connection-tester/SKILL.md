---
name: discord-connection-tester
description: A skill to test the Discord connection, validate the bot token, and check if the bot can connect to the Discord Gateway.
---

# Discord Connection Tester

This skill provides resources and instructions to test and troubleshoot the Discord bot's connection to the Discord API and Gateway.

## How to Test the Connection

1. Ensure the `DISCORD_TOKEN` is set in your [.env](file:///C:/Users/mobil/alan-code/Alan%20Map%20Game/.env) file.
2. Run the connection test script using the terminal:
   ```bash
   python .agents/skills/discord_connection_tester/scripts/test_connection.py
   ```

## Troubleshooting Common Issues

- **Invalid Token (`LoginFailure`)**: If the token is invalid or has been reset, the test script will fail with a login error. Make sure the token in the `.env` file matches the one from the Discord Developer Portal.
- **Network Issues**: If the bot cannot connect to the gateway, check if there's a firewall or proxy blocking Discord's gateway endpoints (`gateway.discord.gg`).
- **Intents**: Make sure the appropriate intents (like Message Content or Guild Members) are enabled in the Discord Developer Portal if your bot requires them.
