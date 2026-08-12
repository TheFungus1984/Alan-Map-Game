import sqlite3
import os
from game_logic import Player, Faction

# Define default database file path in the workspace
DB_PATH = os.path.join(os.path.dirname(__file__), "game.db")

def get_connection():
    """
    Returns a connection to the SQLite database.
    Enables Row access to fetch column values by name.
    Enables Foreign Key constraints.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """
    Initializes the database by creating the factions, players, and game_days tables if they do not exist.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        
        # Factions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS factions (
                faction_name TEXT PRIMARY KEY,
                faction_size INTEGER NOT NULL DEFAULT 1,
                faction_bank INTEGER NOT NULL DEFAULT 0
            );
        """)
        
        # Players table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS players (
                name TEXT PRIMARY KEY,
                nation TEXT NOT NULL,
                territory INTEGER NOT NULL DEFAULT 0,
                points INTEGER NOT NULL DEFAULT 0,
                bank INTEGER NOT NULL DEFAULT 0,
                is_in_faction INTEGER NOT NULL DEFAULT 0,
                faction_name TEXT,
                has_rolled INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (faction_name) REFERENCES factions(faction_name) ON DELETE SET NULL
            );
        """)
        
        # Check if migration is needed for existing databases created before has_rolled was added
        cursor.execute("PRAGMA table_info(players);")
        columns = [row['name'] for row in cursor.fetchall()]
        if 'has_rolled' not in columns:
            cursor.execute("ALTER TABLE players ADD COLUMN has_rolled INTEGER NOT NULL DEFAULT 0;")

        # Game days table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS game_days (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                day_count INTEGER NOT NULL DEFAULT 0
            );
        """)

        # Ensure initial row for day_count exists
        cursor.execute("SELECT day_count FROM game_days WHERE id = 1")
        if cursor.fetchone() is None:
            cursor.execute("INSERT INTO game_days (id, day_count) VALUES (1, 0)")
            
        conn.commit()
    finally:
        conn.close()

def save_player(player):
    """
    Saves a Player object (or dictionary containing player data) to the players table.
    """
    if isinstance(player, Player):
        name = player.name
        nation = player.nation
        territory = player.territory
        points = player.points
        bank = player.bank
        is_in_faction = 1 if player.is_in_faction else 0
        faction_name = getattr(player, 'faction_name', None)
        has_rolled = 1 if getattr(player, 'has_rolled', False) else 0
    elif isinstance(player, dict):
        name = player.get('name')
        nation = player.get('nation')
        territory = player.get('territory', 0)
        points = player.get('points', 0)
        bank = player.get('bank', 0)
        is_in_faction = 1 if player.get('is_in_faction') else 0
        faction_name = player.get('faction_name')
        has_rolled = 1 if player.get('has_rolled', False) else 0
    else:
        raise TypeError("player must be an instance of Player or a dictionary")

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO players (name, nation, territory, points, bank, is_in_faction, faction_name, has_rolled)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, nation, territory, points, bank, is_in_faction, faction_name, has_rolled))
        conn.commit()
    finally:
        conn.close()

def get_player(name):
    """
    Retrieves a Player object by name from the database.
    Returns a Player instance or None if not found.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT name, nation, territory, points, bank, is_in_faction, faction_name, has_rolled 
            FROM players 
            WHERE name = ?
        """, (name,))
        row = cursor.fetchone()
        if row:
            player = Player(
                name=row['name'],
                nation=row['nation'],
                territory=row['territory'],
                points=row['points'],
                bank=row['bank'],
                is_in_faction=bool(row['is_in_faction']),
                has_rolled=bool(row['has_rolled'])
            )
            # Attach the faction name attribute to the Player instance
            if row['faction_name']:
                player.faction_name = row['faction_name']
            return player
        return None
    finally:
        conn.close()

def delete_player(name):
    """
    Deletes a player by name from the database.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM players WHERE name = ?", (name,))
        conn.commit()
    finally:
        conn.close()

def save_faction(faction):
    """
    Saves a Faction object (or dictionary containing faction data) to the factions table.
    """
    if isinstance(faction, Faction):
        faction_name = faction.faction_name
        faction_size = faction.faction_size
        faction_bank = faction.faction_bank
    elif isinstance(faction, dict):
        faction_name = faction.get('faction_name')
        faction_size = faction.get('faction_size', 1)
        faction_bank = faction.get('faction_bank', 0)
    else:
        raise TypeError("faction must be an instance of Faction or a dictionary")

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO factions (faction_name, faction_size, faction_bank)
            VALUES (?, ?, ?)
        """, (faction_name, faction_size, faction_bank))
        conn.commit()
    finally:
        conn.close()

def get_faction(faction_name):
    """
    Retrieves a Faction object by name from the database.
    Returns a Faction instance or None if not found.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT faction_name, faction_size, faction_bank 
            FROM factions 
            WHERE faction_name = ?
        """, (faction_name,))
        row = cursor.fetchone()
        if row:
            return Faction(
                faction_size=row['faction_size'],
                faction_name=row['faction_name'],
                faction_bank=row['faction_bank']
            )
        return None
    finally:
        conn.close()

def delete_faction(faction_name):
    """
    Deletes a faction by name from the database.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM factions WHERE faction_name = ?", (faction_name,))
        conn.commit()
    finally:
        conn.close()

def list_players():
    """
    Retrieves all players from the database and returns them as a list of Player objects.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT name, nation, territory, points, bank, is_in_faction, faction_name, has_rolled FROM players")
        rows = cursor.fetchall()
        players = []
        for row in rows:
            player = Player(
                name=row['name'],
                nation=row['nation'],
                territory=row['territory'],
                points=row['points'],
                bank=row['bank'],
                is_in_faction=bool(row['is_in_faction']),
                has_rolled=bool(row['has_rolled'])
            )
            if row['faction_name']:
                player.faction_name = row['faction_name']
            players.append(player)
        return players
    finally:
        conn.close()

def list_factions():
    """
    Retrieves all factions from the database and returns them as a list of Faction objects.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT faction_name, faction_size, faction_bank FROM factions")
        rows = cursor.fetchall()
        factions = []
        for row in rows:
            factions.append(Faction(
                faction_size=row['faction_size'],
                faction_name=row['faction_name'],
                faction_bank=row['faction_bank']
            ))
        return factions
    finally:
        conn.close()

def track_days():
    """
    Tracks the number of days that have passed since the game started.
    This function can be expanded to include more complex day tracking logic.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS game_days (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                day_count INTEGER NOT NULL DEFAULT 0
            );
        """)
        cursor.execute("SELECT day_count FROM game_days WHERE id = 1")
        row = cursor.fetchone()
        if row is None:
            cursor.execute("INSERT INTO game_days (id, day_count) VALUES (1, 0)")
            conn.commit()
            return 0
        else:
            return row['day_count']
    finally:
        conn.close()

def increment_days():
    """
    Increments the day count in the database by 1.
    """
    track_days() # Ensure game_days table and row 1 exist
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE game_days SET day_count = day_count + 1 WHERE id = 1")
        conn.commit()
    finally:
        conn.close()

# Initialize the database immediately when the module is run directly
if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("Database initialized successfully at:", DB_PATH)
