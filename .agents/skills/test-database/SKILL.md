---
name: test-database
description: A skill to verify that game commands properly update the database and won't result in data loss or corruption.
---

# Test Database Skill

This skill provides a test suite to verify the operations and data integrity constraints of the SQLite database defined in [db.py](file:///C:/Users/mobil/alan-code/Alan%20Map%20Game/db.py).

## Purpose

The skill runs unit tests covering database CRUD operations and enforces integrity constraints:
- **Initialization**: Ensures tables are created with proper columns and constraints.
- **Player Operations**: Verifies inserting, retrieving, updating, listing, and deleting player data.
- **Faction Operations**: Verifies inserting, retrieving, updating, listing, and deleting faction data.
- **Foreign Key Enforcement**: Ensures SQLite foreign key constraints are active on all connections, preventing players from referencing non-existent factions.
- **Cascading Deletions**: Verifies that deleting a faction correctly sets the associated player's `faction_name` to `NULL` (`ON DELETE SET NULL`) without affecting other player data, preventing orphaned references.

## How to Run the Tests

Execute the unit test script from the project root:
```bash
python .agents/skills/test-database/scripts/run_db_tests.py
```
