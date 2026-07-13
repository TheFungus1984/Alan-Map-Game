import unittest
import sys
import os

# Add workspace path to system path to import game_logic
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..")))

from game_logic import Player, Faction, Players, Factions

class TestPlayerLogic(unittest.TestCase):

    def setUp(self):
        # Clear dictionaries to start fresh
        Players.clear()
        Factions.clear()
        # Initialize test players
        self.player1 = Player(
            name="Alice",
            nation="Camelot",
            territory=50,
            points=100,
            bank=500,
            is_in_faction=False
        )
        self.player2 = Player(
            name="Bob",
            nation="Narnia",
            territory=30,
            points=50,
            bank=200,
            is_in_faction=False
        )

    def test_init(self):
        """Test Player initialization and global Players registry."""
        self.assertEqual(self.player1.name, "Alice")
        self.assertEqual(self.player1.nation, "Camelot")
        self.assertEqual(self.player1.territory, 50)
        self.assertEqual(self.player1.points, 100)
        self.assertEqual(self.player1.bank, 500)
        self.assertFalse(self.player1.is_in_faction)
        
        # Verify it registers in the global dict
        self.assertIn("Alice", Players)
        self.assertEqual(Players["Alice"]["nation"], "Camelot")

    def test_point_roll(self):
        """Test the point_roll method and verify points are added."""
        initial_points = self.player1.points
        # Run point roll (name argument is required by method signature but not used)
        self.player1.point_roll("Alice")
        # Since roll is random (1-10000), points should increase by at least 5
        self.assertGreater(self.player1.points, initial_points)

    def test_bank_points(self):
        """Test banking points successfully and failing due to insufficient points."""
        # Success case
        self.player1.bank_points("Alice", 40)
        self.assertEqual(self.player1.points, 60)
        self.assertEqual(self.player1.bank, 540)

        # Insufficient points case
        self.player1.bank_points("Alice", 100)  # tries to bank more than 60
        self.assertEqual(self.player1.points, 60)  # points unchanged
        self.assertEqual(self.player1.bank, 540)  # bank unchanged

    def test_withdraw_points(self):
        """Test withdrawing points from bank successfully and failing due to insufficient bank."""
        # Success case
        self.player1.withdraw_points("Alice", 100)
        self.assertEqual(self.player1.bank, 400)
        self.assertEqual(self.player1.points, 200)

        # Insufficient bank case
        self.player1.withdraw_points("Alice", 1000)  # tries to withdraw more than 400
        self.assertEqual(self.player1.bank, 400)  # bank unchanged
        self.assertEqual(self.player1.points, 200)  # points unchanged

    def test_info(self):
        """Test that info method executes correctly and shows faction info."""
        import io
        import contextlib
        
        # Test when not in faction
        f = io.StringIO()
        with contextlib.redirect_stdout(f):
            self.player1.info("Alice")
        output = f.getvalue()
        self.assertIn("Nation: Camelot", output)
        self.assertIn("Territory: 50", output)
        self.assertIn("Points: 100", output)
        self.assertIn("Bank: 500", output)
        self.assertIn("Faction: None", output)

        # Test when in faction
        self.player1.is_in_faction = True
        self.player1.faction_name = "Knights"
        f = io.StringIO()
        with contextlib.redirect_stdout(f):
            self.player1.info("Alice")
        output = f.getvalue()
        self.assertIn("Faction: Knights", output)

    def test_add_territory(self):
        """Test claiming new territory successfully and failing due to insufficient points."""
        # Success case: cost is 20 points
        self.player1.add_territory("Alice", 20)
        self.assertEqual(self.player1.points, 80)
        self.assertEqual(self.player1.territory, 70)

        # Insufficient points case
        self.player1.add_territory("Alice", 100)  # tries to spend 100 points when they have 80
        self.assertEqual(self.player1.points, 80)
        self.assertEqual(self.player1.territory, 70)

    def test_attack_territory(self):
        """Test attacking territory successfully and failing due to insufficient points."""
        # Success case: attacking costs double the territory size
        # Alice has 100 points, attacking Camelot territory size 10 (needs 20 points, since 10 <= 100/2)
        self.player1.attack_territory("Alice", self.player2, 10)
        self.assertEqual(self.player1.points, 80)
        self.assertEqual(self.player1.territory, 60)
        self.assertEqual(self.player2.territory, 20)

        # Insufficient points case
        # Bob has 50 points, attacking Alice territory size 30 (requires 60 points, which is > 50/2)
        self.player2.attack_territory("Bob", self.player1, 30)
        self.assertEqual(self.player2.points, 50)
        self.assertEqual(self.player2.territory, 20)
        self.assertEqual(self.player1.territory, 60)

    def test_create_faction(self):
        """Test creating a faction successfully and handling already-in-faction state."""
        # Success case
        self.player1.create_faction("Alice", "Knights")
        self.assertTrue(self.player1.is_in_faction)
        self.assertIn("Knights", Factions)
        self.assertEqual(Factions["Knights"]["faction_size"], 1)

        # Already in faction case
        self.player1.create_faction("Alice", "Dragons")
        self.assertNotIn("Dragons", Factions) # Should not create another faction

    def test_join_faction(self):
        """Test joining a faction."""
        # Join faction
        self.player1.join_faction("Alice", "Knights")
        self.assertTrue(self.player1.is_in_faction)

        # Try joining when already in one
        self.player1.join_faction("Alice", "Dragons") # Should warn, keep state True
        self.assertTrue(self.player1.is_in_faction)

    def test_leave_faction(self):
        """Test leaving a faction."""
        # Set is_in_faction to True first
        self.player1.is_in_faction = True
        self.player1.leave_faction("Alice", "Knights")
        self.assertFalse(self.player1.is_in_faction)

        # Leave when not in one
        self.player1.leave_faction("Alice", "Knights")
        self.assertFalse(self.player1.is_in_faction)

    def test_negative_zero_values(self):
        """Verify that negative and zero values are rejected across banking, withdrawing, and claiming."""
        # 1. Bank points validation
        initial_points, initial_bank = self.player1.points, self.player1.bank
        self.player1.bank_points("Alice", -10)
        self.assertEqual(self.player1.points, initial_points)
        self.assertEqual(self.player1.bank, initial_bank)
        self.player1.bank_points("Alice", 0)
        self.assertEqual(self.player1.points, initial_points)
        self.assertEqual(self.player1.bank, initial_bank)

        # 2. Withdraw points validation
        self.player1.withdraw_points("Alice", -5)
        self.assertEqual(self.player1.points, initial_points)
        self.assertEqual(self.player1.bank, initial_bank)
        self.player1.withdraw_points("Alice", 0)
        self.assertEqual(self.player1.points, initial_points)
        self.assertEqual(self.player1.bank, initial_bank)

        # 3. Add territory validation
        initial_territory = self.player1.territory
        self.player1.add_territory("Alice", -1)
        self.assertEqual(self.player1.points, initial_points)
        self.assertEqual(self.player1.territory, initial_territory)
        self.player1.add_territory("Alice", 0)
        self.assertEqual(self.player1.points, initial_points)
        self.assertEqual(self.player1.territory, initial_territory)

        # 4. Attack territory validation
        self.player1.attack_territory("Alice", self.player2, -5)
        self.assertEqual(self.player1.points, initial_points)
        self.assertEqual(self.player1.territory, initial_territory)
        self.player1.attack_territory("Alice", self.player2, 0)
        self.assertEqual(self.player1.points, initial_points)
        self.assertEqual(self.player1.territory, initial_territory)

    def test_attack_territory_self_and_insufficient_target(self):
        """Verify that a player cannot attack themselves or target with insufficient territory."""
        # Self-attack prevention
        initial_points = self.player1.points
        initial_territory = self.player1.territory
        self.player1.attack_territory("Alice", self.player1, 5)
        self.assertEqual(self.player1.points, initial_points)
        self.assertEqual(self.player1.territory, initial_territory)

        # Target insufficient territory
        # self.player2 has 30 territory, Alice attacks for 40 territory
        self.player1.attack_territory("Alice", self.player2, 40)
        self.assertEqual(self.player1.points, initial_points)
        self.assertEqual(self.player1.territory, initial_territory)
        self.assertEqual(self.player2.territory, 30)

    def test_faction_size_tracking_and_membership(self):
        """Verify faction size increases/decreases on join/leave and faction_name is set/cleared."""
        # Create faction
        self.player1.create_faction("Alice", "CamelotKnights")
        self.assertEqual(self.player1.faction_name, "CamelotKnights")
        self.assertEqual(Factions["CamelotKnights"]["faction_size"], 1)

        # Join faction
        self.player2.join_faction("Bob", "CamelotKnights")
        self.assertEqual(self.player2.faction_name, "CamelotKnights")
        self.assertEqual(Factions["CamelotKnights"]["faction_size"], 2)

        # Leave faction
        self.player2.leave_faction("Bob", "CamelotKnights")
        self.assertIsNone(self.player2.faction_name)
        self.assertEqual(Factions["CamelotKnights"]["faction_size"], 1)

        self.player1.leave_faction("Alice", "CamelotKnights")
        self.assertIsNone(self.player1.faction_name)
        self.assertEqual(Factions["CamelotKnights"]["faction_size"], 0)

if __name__ == "__main__":
    unittest.main()
