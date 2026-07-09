import unittest
import os
import sys
import sqlite3

# Add workspace path to system path to import db and game_logic
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..")))

import db
from game_logic import Player, Faction

TEST_DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "test_game.db"))

class TestDatabaseLogic(unittest.TestCase):

    def setUp(self):
        # Override the database path to a separate test database
        db.DB_PATH = TEST_DB_PATH
        # Remove any existing test database file
        if os.path.exists(TEST_DB_PATH):
            os.remove(TEST_DB_PATH)
        # Initialize tables
        db.init_db()

    def tearDown(self):
        # Clean up database file after test runs
        if os.path.exists(TEST_DB_PATH):
            try:
                os.remove(TEST_DB_PATH)
            except PermissionError:
                pass

    def test_database_initialization(self):
        """Verify that factions and players tables are successfully initialized."""
        conn = db.get_connection()
        try:
            cursor = conn.cursor()
            # Check players table columns
            cursor.execute("PRAGMA table_info(players);")
            columns = {row['name'] for row in cursor.fetchall()}
            expected_columns = {'name', 'nation', 'territory', 'points', 'bank', 'is_in_faction', 'faction_name'}
            self.assertTrue(expected_columns.issubset(columns), f"Missing columns in players table. Found: {columns}")

            # Check factions table columns
            cursor.execute("PRAGMA table_info(factions);")
            columns = {row['name'] for row in cursor.fetchall()}
            expected_columns = {'faction_name', 'faction_size', 'faction_bank'}
            self.assertTrue(expected_columns.issubset(columns), f"Missing columns in factions table. Found: {columns}")
        finally:
            conn.close()

    def test_player_crud(self):
        """Verify player CRUD operations: save, get, list, and delete."""
        # Create a test player
        player = Player(
            name="Alice",
            nation="Camelot",
            territory=10,
            points=100,
            bank=500,
            is_in_faction=False
        )
        # Save player
        db.save_player(player)

        # Retrieve player and verify details
        retrieved = db.get_player("Alice")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.name, "Alice")
        self.assertEqual(retrieved.nation, "Camelot")
        self.assertEqual(retrieved.territory, 10)
        self.assertEqual(retrieved.points, 100)
        self.assertEqual(retrieved.bank, 500)
        self.assertFalse(retrieved.is_in_faction)
        self.assertIsNone(getattr(retrieved, 'faction_name', None))

        # Update details and save again
        retrieved.points = 150
        retrieved.territory = 25
        db.save_player(retrieved)

        # Retrieve updated player
        updated = db.get_player("Alice")
        self.assertEqual(updated.points, 150)
        self.assertEqual(updated.territory, 25)

        # List players
        players = db.list_players()
        self.assertEqual(len(players), 1)
        self.assertEqual(players[0].name, "Alice")

        # Delete player
        db.delete_player("Alice")
        self.assertIsNone(db.get_player("Alice"))
        self.assertEqual(len(db.list_players()), 0)

    def test_faction_crud(self):
        """Verify faction CRUD operations: save, get, list, and delete."""
        # Create a test faction
        faction = Faction(
            faction_size=3,
            faction_name="RoundTable",
            faction_bank=1000
        )
        # Save faction
        db.save_faction(faction)

        # Retrieve faction
        retrieved = db.get_faction("RoundTable")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.faction_name, "RoundTable")
        self.assertEqual(retrieved.faction_size, 3)
        self.assertEqual(retrieved.faction_bank, 1000)

        # Update and save again
        retrieved.faction_size = 4
        retrieved.faction_bank = 1200
        db.save_faction(retrieved)

        # Verify update
        updated = db.get_faction("RoundTable")
        self.assertEqual(updated.faction_size, 4)
        self.assertEqual(updated.faction_bank, 1200)

        # List factions
        factions = db.list_factions()
        self.assertEqual(len(factions), 1)
        self.assertEqual(factions[0].faction_name, "RoundTable")

        # Delete faction
        db.delete_faction("RoundTable")
        self.assertIsNone(db.get_faction("RoundTable"))
        self.assertEqual(len(db.list_factions()), 0)

    def test_foreign_key_constraints(self):
        """Verify referential integrity. Saving a player with non-existent faction should fail."""
        player = Player(
            name="Bob",
            nation="Narnia",
            territory=5,
            points=50,
            bank=200,
            is_in_faction=True
        )
        # Manually attach a non-existent faction_name
        player.faction_name = "GhostFaction"

        # This should fail if foreign keys are enabled on connection
        with self.assertRaises(sqlite3.IntegrityError):
            db.save_player(player)

    def test_cascade_delete_faction(self):
        """Verify that deleting a faction leaves the player intact but sets faction_name to NULL."""
        # 1. Create and save a faction
        faction = Faction(faction_size=1, faction_name="Knights", faction_bank=0)
        db.save_faction(faction)

        # 2. Create and save a player in that faction
        player = Player(
            name="Alice",
            nation="Camelot",
            territory=50,
            points=100,
            bank=500,
            is_in_faction=True
        )
        player.faction_name = "Knights"
        db.save_player(player)

        # Double check relation exists
        retrieved = db.get_player("Alice")
        self.assertEqual(retrieved.faction_name, "Knights")

        # 3. Delete the faction
        db.delete_faction("Knights")

        # 4. Verify player is still in the database but their faction_name has been set to NULL (None)
        player_after_delete = db.get_player("Alice")
        self.assertIsNotNone(player_after_delete)
        self.assertEqual(player_after_delete.name, "Alice")
        self.assertIsNone(getattr(player_after_delete, 'faction_name', None))

if __name__ == "__main__":
    unittest.main()
