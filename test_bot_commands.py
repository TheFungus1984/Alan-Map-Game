import unittest
import asyncio
import os
import sys
from unittest.mock import AsyncMock, MagicMock

# Set up test database path before importing db
os.environ["DATABASE_URL"] = "test_game.db"
# We can also patch db.DB_PATH or let it write to the default, but let's override DB_PATH in db.py to be clean.
# Actually, since DB_PATH is imported from db, we can set db.DB_PATH = "test_game.db" after import.

import db
import game_logic
import bot

class TestBotCommands(unittest.IsolatedAsyncioTestCase):

    @classmethod
    def setUpClass(cls):
        cls.test_db = os.path.join(os.path.dirname(__file__), "test_game.db")
        db.DB_PATH = cls.test_db
        if os.path.exists(cls.test_db):
            try:
                os.remove(cls.test_db)
            except PermissionError:
                pass
        db.init_db()

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(cls.test_db):
            try:
                os.remove(cls.test_db)
            except PermissionError:
                pass

    def setUp(self):
        # Clear tables
        conn = db.get_connection()
        try:
            conn.execute("DELETE FROM players;")
            conn.execute("DELETE FROM factions;")
            conn.commit()
        finally:
            conn.close()

        # Mock discord.Interaction
        self.interaction = MagicMock()
        self.interaction.user.name = "TestPlayer"
        self.interaction.response = MagicMock()
        self.interaction.response.is_done = MagicMock(return_value=False)
        self.interaction.response.send_message = AsyncMock()
        self.interaction.followup = AsyncMock()

    async def test_ping_command(self):
        from unittest.mock import patch, PropertyMock
        with patch('bot.DiscordBot.latency', new_callable=PropertyMock) as mock_lat:
            mock_lat.return_value = 0.042
            await bot.ping.callback(self.interaction)
            self.interaction.response.send_message.assert_called_once_with("🏓 Pong! Latency: 42ms")

    async def test_game_day_command(self):
        current_day = db.track_days()
        await bot.game_day.callback(self.interaction)
        self.interaction.response.send_message.assert_called_once_with(f"📅 Current game day: Day {current_day}")

    async def test_echo_command(self):
        await bot.echo.callback(self.interaction, message="Hello World", ephemeral=True)
        self.interaction.response.send_message.assert_called_once_with("Hello World", ephemeral=True)

    async def test_player_init_command(self):
        # Run player_init command
        await bot.player_init.callback(
            self.interaction,
            nation="Atlantis",
            territory=10,
            points=100,
            bank=50,
            is_in_faction=False
        )
        
        # Verify response was sent
        self.interaction.response.send_message.assert_called_once_with(
            "Player 'TestPlayer' initialized successfully with nation 'Atlantis'!"
        )

        # Check database
        p = db.get_player("TestPlayer")
        self.assertIsNotNone(p)
        self.assertEqual(p.name, "TestPlayer")
        self.assertEqual(p.nation, "Atlantis")
        self.assertEqual(p.territory, 10)
        self.assertEqual(p.points, 100)
        self.assertEqual(p.bank, 50)
        self.assertFalse(p.is_in_faction)

    async def test_point_roll_command(self):
        # Create player first
        p = game_logic.Player("TestPlayer", "Atlantis", 10, 100, 50, False)
        db.save_player(p)

        await bot.point_roll.callback(self.interaction)

        # Verify response sent
        self.interaction.response.send_message.assert_called_once()
        sent_msg = self.interaction.response.send_message.call_args[0][0]
        self.assertIn("Your roll was:", sent_msg)
        self.assertIn("You have received", sent_msg)

        # Check database updated
        p_after = db.get_player("TestPlayer")
        self.assertGreater(p_after.points, 100)

    async def test_bank_and_withdraw_commands(self):
        p = game_logic.Player("TestPlayer", "Atlantis", 10, 100, 50, False)
        db.save_player(p)

        # Test bank_points command
        await bot.bank_points.callback(self.interaction, banked_points=40)
        p_banked = db.get_player("TestPlayer")
        self.assertEqual(p_banked.points, 60)
        self.assertEqual(p_banked.bank, 90)

        # Test withdraw_points command
        self.interaction.response.send_message.reset_mock()
        await bot.withdraw_points.callback(self.interaction, withdraw_amount=30)
        p_withdrawn = db.get_player("TestPlayer")
        self.assertEqual(p_withdrawn.points, 90)
        self.assertEqual(p_withdrawn.bank, 60)

    async def test_info_command(self):
        # 1. Test when player is not in a faction
        p = game_logic.Player("TestPlayer", "Atlantis", 10, 100, 50, False)
        db.save_player(p)

        await bot.info.callback(self.interaction)
        self.interaction.response.send_message.assert_called_once()
        sent_msg = self.interaction.response.send_message.call_args[0][0]
        self.assertIn("Nation: Atlantis", sent_msg)
        self.assertIn("Territory: 10", sent_msg)
        self.assertIn("Faction: None", sent_msg)

        # 2. Test when player is in a faction
        self.interaction.response.send_message.reset_mock()
        # Save the faction first to satisfy the foreign key constraint
        faction = game_logic.Faction(faction_size=1, faction_name="Alliance", faction_bank=0)
        db.save_faction(faction)

        p.is_in_faction = True
        p.faction_name = "Alliance"
        db.save_player(p)

        await bot.info.callback(self.interaction)
        self.interaction.response.send_message.assert_called_once()
        sent_msg = self.interaction.response.send_message.call_args[0][0]
        self.assertIn("Faction: Alliance", sent_msg)

    async def test_add_territory_command(self):
        p = game_logic.Player("TestPlayer", "Atlantis", 10, 100, 50, False)
        db.save_player(p)

        await bot.add_territory.callback(self.interaction, new_territory=20)
        p_after = db.get_player("TestPlayer")
        self.assertEqual(p_after.points, 80)
        self.assertEqual(p_after.territory, 30)

    async def test_attack_territory_command(self):
        p1 = game_logic.Player("TestPlayer", "Atlantis", 10, 100, 50, False)
        p2 = game_logic.Player("TargetPlayer", "Lemuria", 20, 50, 0, False)
        db.save_player(p1)
        db.save_player(p2)

        await bot.attack_territory.callback(self.interaction, target_player_name="TargetPlayer", new_territory=5)
        p1_after = db.get_player("TestPlayer")
        p2_after = db.get_player("TargetPlayer")
        
        self.assertEqual(p1_after.points, 90)
        self.assertEqual(p1_after.territory, 15)
        self.assertEqual(p2_after.territory, 15)

    async def test_faction_commands(self):
        p = game_logic.Player("TestPlayer", "Atlantis", 10, 100, 50, False)
        db.save_player(p)

        # Test faction_init command
        await bot.faction_init.callback(self.interaction, faction_name="Alliance", faction_size=1, faction_bank=100)
        faction = db.get_faction("Alliance")
        self.assertIsNotNone(faction)
        self.assertEqual(faction.faction_name, "Alliance")
        self.assertEqual(faction.faction_size, 1)
        self.assertEqual(faction.faction_bank, 100)

        # Test create_faction command
        self.interaction.response.send_message.reset_mock()
        await bot.create_faction.callback(self.interaction, faction_name="Horde")
        p_faction = db.get_player("TestPlayer")
        self.assertTrue(p_faction.is_in_faction)
        self.assertEqual(p_faction.faction_name, "Horde")
        horde = db.get_faction("Horde")
        self.assertIsNotNone(horde)

        # Test leave_faction command
        self.interaction.response.send_message.reset_mock()
        await bot.leave_faction.callback(self.interaction, faction_name="Horde")
        p_left = db.get_player("TestPlayer")
        self.assertFalse(p_left.is_in_faction)
        self.assertIsNone(p_left.faction_name)

        # Test join_faction command
        self.interaction.response.send_message.reset_mock()
        await bot.join_faction.callback(self.interaction, faction_name="Alliance")
        p_joined = db.get_player("TestPlayer")
        self.assertTrue(p_joined.is_in_faction)
        self.assertEqual(p_joined.faction_name, "Alliance")

    async def test_help_command(self):
        # Run help command for a player that does not exist in DB
        await bot.help_command.callback(self.interaction)
        self.interaction.response.send_message.assert_called_once()
        sent_msg = self.interaction.response.send_message.call_args[0][0]
        self.assertIn("Commands:", sent_msg)
        self.assertIn("roll - Roll for points", sent_msg)

    async def test_day_tasks_and_roll_limit(self):
        # Create player
        p = game_logic.Player("TestPlayer", "Atlantis", 10, 100, 50, False)
        db.save_player(p)
        self.assertFalse(db.get_player("TestPlayer").has_rolled)

        # 1. First roll succeeds
        await bot.point_roll.callback(self.interaction)
        p_after = db.get_player("TestPlayer")
        self.assertTrue(p_after.has_rolled)

        # 2. Second roll on same day is blocked
        self.interaction.response.send_message.reset_mock()
        await bot.point_roll.callback(self.interaction)
        sent_msg = self.interaction.response.send_message.call_args[0][0]
        self.assertIn("You have already rolled!", sent_msg)

        # 3. Trigger day_tasks
        initial_days = db.track_days()
        await bot.day_tasks()

        # 4. Verify day count incremented and has_rolled reset to False
        self.assertEqual(db.track_days(), initial_days + 1)
        self.assertFalse(db.get_player("TestPlayer").has_rolled)

        # 5. Third roll on new day succeeds again
        self.interaction.response.send_message.reset_mock()
        await bot.point_roll.callback(self.interaction)
        sent_msg = self.interaction.response.send_message.call_args[0][0]
        self.assertIn("Your roll was:", sent_msg)
        self.assertTrue(db.get_player("TestPlayer").has_rolled)

if __name__ == "__main__":
    unittest.main()
