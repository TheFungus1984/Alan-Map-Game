---
name: test-player-logic
description: A skill to create a player object and run a suite of unit tests verifying all Player methods.
---

# Test Player Logic Skill

This skill provides a test suite to verify the logic of the `Player` class and its methods defined in [game_logic.py](file:///C:/Users/mobil/alan-code/Alan%20Map%20Game/game_logic.py).

## Purpose

The skill helps developers verify changes to the core game logic by running unit tests covering the following `Player` methods:
- `__init__`: Registration and attribute setup.
- `point_roll`: Validates random roll generation and points allocation.
- `bank_points`: Verifies transferring points to/from the bank.
- `withdraw_points`: Verifies bank withdrawals.
- `info`: Ensures console-based information reports execute.
- `add_territory`: Checks claiming logic and point deductions.
- `attack_territory`: Checks attacking other players' territories and correct point/territory changes.
- `create_faction`: Checks establishing a new faction.
- `join_faction` and `leave_faction`: Ensures correct transitions in faction membership states.

## How to Run the Tests

Execute the unit test script from the project root:
```bash
python .agents/skills/test-player-logic/scripts/run_tests.py
```
