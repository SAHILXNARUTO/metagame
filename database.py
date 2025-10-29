# database.py
import sqlite3
import json
from datetime import datetime

class Database:
    def __init__(self):
        self.conn = sqlite3.connect('metagame_enhanced.db', check_same_thread=False)
        # Enable WAL mode for better performance
        self.conn.execute('PRAGMA journal_mode=WAL')
        self.conn.execute('PRAGMA synchronous=NORMAL')
        self.conn.execute('PRAGMA cache_size=-64000')
        self.conn.execute('PRAGMA foreign_keys=ON')
        self.create_tables()
    
    def create_tables(self):
        # Enhanced Users table with all required columns
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                xp INTEGER DEFAULT 0,
                level INTEGER DEFAULT 1,
                daily_streak INTEGER DEFAULT 0,
                total_messages INTEGER DEFAULT 0,
                total_chats INTEGER DEFAULT 0,
                coins INTEGER DEFAULT 0,
                last_active DATE,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_streak_check DATE,
                referred_by INTEGER DEFAULT NULL,
                referral_count INTEGER DEFAULT 0,
                total_quests_completed INTEGER DEFAULT 0,
                equipped_item INTEGER DEFAULT NULL,
                achievement_points INTEGER DEFAULT 0
            )
        ''')
        
        # Enhanced user_daily_stats table with ALL required columns
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS user_daily_stats (
                user_id INTEGER,
                date DATE,
                active_hours TEXT DEFAULT '',
                media_types_used TEXT DEFAULT '',
                emojis_used TEXT DEFAULT '',
                questions_asked INTEGER DEFAULT 0,
                long_messages INTEGER DEFAULT 0,
                very_long_messages INTEGER DEFAULT 0,
                laugh_emojis INTEGER DEFAULT 0,
                stickers_sent INTEGER DEFAULT 0,
                precision_messages INTEGER DEFAULT 0,
                greeting_count INTEGER DEFAULT 0,
                polite_words INTEGER DEFAULT 0,
                heart_emojis INTEGER DEFAULT 0,
                star_emojis INTEGER DEFAULT 0,
                fire_emojis INTEGER DEFAULT 0,
                celebration_emojis INTEGER DEFAULT 0,
                PRIMARY KEY (user_id, date)
            )
        ''')
        
        # Friends table
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS friends (
                user_id INTEGER,
                friend_id INTEGER,
                friendship_level INTEGER DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, friend_id)
            )
        ''')
        
        # User relationships (rivals)
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS user_relationships (
                user_id INTEGER,
                target_id INTEGER,
                relationship_type TEXT DEFAULT 'rival',
                xp_difference INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, target_id)
            )
        ''')
        
        # Enhanced Quests table
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS quests (
                quest_id INTEGER PRIMARY KEY,
                name TEXT,
                description TEXT,
                quest_type TEXT,
                target_value INTEGER,
                xp_reward INTEGER,
                coin_reward INTEGER DEFAULT 0,
                is_daily BOOLEAN DEFAULT 0,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Daily quests storage
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS daily_quests (
                date DATE PRIMARY KEY,
                quest_data TEXT
            )
        ''')
        
        # User achievements
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS user_achievements (
                user_id INTEGER,
                achievement_key TEXT,
                earned_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, achievement_key)
            )
        ''')
        
        # Enhanced user_daily_progress table
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS user_daily_progress (
                user_id INTEGER,
                date DATE,
                messages_sent INTEGER DEFAULT 0,
                chats_used INTEGER DEFAULT 0,
                gifs_sent INTEGER DEFAULT 0,
                photos_sent INTEGER DEFAULT 0,
                voice_sent INTEGER DEFAULT 0,
                emojis_used INTEGER DEFAULT 0,
                replies_sent INTEGER DEFAULT 0,
                completed_quests TEXT DEFAULT '',
                login_bonus_claimed BOOLEAN DEFAULT 0,
                audio_sent INTEGER DEFAULT 0,
                documents_sent INTEGER DEFAULT 0,
                locations_sent INTEGER DEFAULT 0,
                PRIMARY KEY (user_id, date)
            )
        ''')
        
        # User inventory
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS user_inventory (
                user_id INTEGER,
                item_id INTEGER,
                item_name TEXT,
                item_type TEXT,
                purchased_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                is_equipped BOOLEAN DEFAULT 0,
                PRIMARY KEY (user_id, item_id)
            )
        ''')
        
        # Insert milestone quests
        self._insert_milestone_quests()
        
        self.conn.commit()
        print("✅ Enhanced database setup complete!")

    def _insert_milestone_quests(self):
        """Insert milestone quests if they don't exist"""
        milestone_quests = [
            (100, "👣 First Steps", "Send your first message ever", "first_message", 1, 100, 20, 0),
            (101, "🔥 Streak Builder", "Maintain a 3-day streak", "streak", 3, 150, 30, 0),
            (102, "🎪 Weekend Warrior", "Be active on both Saturday and Sunday", "weekend", 2, 200, 40, 0),
            (103, "🗺️ Chat Explorer", "Message in 10 different chats total", "total_chats", 10, 300, 50, 0),
            (104, "💎 Message Master", "Send 100 total messages", "total_messages", 100, 500, 100, 0),
            (105, "🤝 Friend Inviter", "Invite 3 friends to join", "referral", 3, 300, 75, 0),
            (106, "🎯 Quest Master", "Complete 20 quests total", "total_quests", 20, 400, 80, 0),
            (107, "💰 Coin Collector", "Collect 500 coins", "coin_collector", 500, 200, 0, 0),
            (108, "🏆 Level Champion", "Reach Level 10", "level_up", 10, 500, 100, 0),
            (109, "🛍️ First Purchase", "Buy your first item from shop", "shop", 1, 100, 50, 0),
            (110, "📱 Media Master", "Send all media types (photo, voice, GIF, audio, document, location)", "media_completion", 6, 600, 120, 0),
            (111, "💬 Conversation Pro", "Send 1000 total messages", "total_messages", 1000, 1000, 200, 0),
            (112, "🏅 Achievement Hunter", "Unlock 15 achievements", "achievement_count", 15, 800, 150, 0),
            (113, "⚡ Speed Demon", "Send 10 messages in 5 minutes", "speed_messaging", 1, 400, 80, 0),
            (114, "🌍 Global Chatter", "Message in 20 different chats", "total_chats", 20, 700, 140, 0),
            (115, "💎 Diamond Member", "Reach Level 50", "level_up", 50, 2000, 400, 0),
        ]
        
        for quest in milestone_quests:
            self.conn.execute('''
                INSERT OR IGNORE INTO quests (quest_id, name, description, quest_type, target_value, xp_reward, coin_reward, is_daily)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', quest)

    def add_missing_columns(self):
        """Add any missing columns to existing tables"""
        try:
            # Check and add missing columns to user_daily_stats
            daily_stats_columns = [
                'greeting_count', 'polite_words', 'heart_emojis', 
                'star_emojis', 'fire_emojis', 'celebration_emojis'
            ]
            
            for column in daily_stats_columns:
                try:
                    self.conn.execute(f'ALTER TABLE user_daily_stats ADD COLUMN {column} INTEGER DEFAULT 0')
                    print(f"✅ Added missing column to user_daily_stats: {column}")
                except sqlite3.OperationalError:
                    pass  # Column already exists
            
            # Check and add missing columns to user_daily_progress
            daily_progress_columns = [
                'audio_sent', 'documents_sent', 'locations_sent'
            ]
            
            for column in daily_progress_columns:
                try:
                    self.conn.execute(f'ALTER TABLE user_daily_progress ADD COLUMN {column} INTEGER DEFAULT 0')
                    print(f"✅ Added missing column to user_daily_progress: {column}")
                except sqlite3.OperationalError:
                    pass  # Column already exists
            
            # Check and add missing columns to users
            users_columns = [
                'total_messages', 'total_chats', 'coins', 'last_streak_check',
                'referred_by', 'referral_count', 'total_quests_completed', 
                'equipped_item', 'achievement_points'
            ]
            
            for column in users_columns:
                try:
                    if column in ['referred_by', 'equipped_item']:
                        self.conn.execute(f'ALTER TABLE users ADD COLUMN {column} INTEGER DEFAULT NULL')
                    else:
                        self.conn.execute(f'ALTER TABLE users ADD COLUMN {column} INTEGER DEFAULT 0')
                    print(f"✅ Added missing column to users: {column}")
                except sqlite3.OperationalError:
                    pass  # Column already exists
            
            self.conn.commit()
            
        except Exception as e:
            print(f"⚠️ Column addition warning: {e}")

    def get_user(self, user_id):
        """Get user data"""
        return self.conn.execute(
            'SELECT * FROM users WHERE user_id = ?', (user_id,)
        ).fetchone()

    def create_user(self, user_id, username, first_name, referred_by=None):
        """Create new user"""
        self.conn.execute('''
            INSERT INTO users (user_id, username, first_name, last_active, last_streak_check, referred_by, coins)
            VALUES (?, ?, ?, DATE("now"), DATE("now"), ?, 100)
        ''', (user_id, username, first_name, referred_by))
        self.conn.commit()

    def update_user_xp(self, user_id, xp_gain):
        """Update user XP and level"""
        self.conn.execute(
            'UPDATE users SET xp = xp + ? WHERE user_id = ?',
            (xp_gain, user_id)
        )
        self.conn.commit()

    def get_daily_quests(self, date):
        """Get daily quests for a specific date"""
        return self.conn.execute(
            'SELECT quest_data FROM daily_quests WHERE date = ?', (date,)
        ).fetchone()

    def save_daily_quests(self, date, quests_data):
        """Save daily quests for a date"""
        self.conn.execute(
            'INSERT OR REPLACE INTO daily_quests (date, quest_data) VALUES (?, ?)',
            (date, quests_data)
        )
        self.conn.commit()

    def get_user_daily_progress(self, user_id, date):
        """Get user's daily progress"""
        return self.conn.execute(
            'SELECT * FROM user_daily_progress WHERE user_id = ? AND date = ?',
            (user_id, date)
        ).fetchone()

    def update_user_daily_progress(self, user_id, date, updates):
        """Update user's daily progress"""
        if not updates:
            return
        
        set_clause = ", ".join([f"{key} = {value}" for key, value in updates.items()])
        query = f'''
            INSERT OR REPLACE INTO user_daily_progress (user_id, date, {", ".join(updates.keys())})
            VALUES (?, ?, {", ".join(["?" for _ in updates.values()])})
        '''
        self.conn.execute(query, (user_id, date, *updates.values()))
        self.conn.commit()

    def get_user_daily_stats(self, user_id, date):
        """Get user's daily stats"""
        return self.conn.execute(
            'SELECT * FROM user_daily_stats WHERE user_id = ? AND date = ?',
            (user_id, date)
        ).fetchone()

    def update_user_daily_stats(self, user_id, date, updates):
        """Update user's daily stats"""
        if not updates:
            return
        
        set_clause = ", ".join([f"{key} = {value}" for key, value in updates.items()])
        query = f'''
            INSERT OR REPLACE INTO user_daily_stats (user_id, date, {", ".join(updates.keys())})
            VALUES (?, ?, {", ".join(["?" for _ in updates.values()])})
        '''
        self.conn.execute(query, (user_id, date, *updates.values()))
        self.conn.commit()

    def get_user_achievements(self, user_id):
        """Get user's achievements"""
        return self.conn.execute(
            'SELECT achievement_key FROM user_achievements WHERE user_id = ?',
            (user_id,)
        ).fetchall()

    def add_achievement(self, user_id, achievement_key):
        """Add achievement for user"""
        self.conn.execute(
            'INSERT OR IGNORE INTO user_achievements (user_id, achievement_key) VALUES (?, ?)',
            (user_id, achievement_key)
        )
        self.conn.commit()

    def get_user_inventory(self, user_id):
        """Get user's inventory"""
        return self.conn.execute(
            'SELECT * FROM user_inventory WHERE user_id = ? ORDER BY is_equipped DESC, purchased_at DESC',
            (user_id,)
        ).fetchall()

    def add_to_inventory(self, user_id, item_id, item_name, item_type):
        """Add item to user's inventory"""
        self.conn.execute(
            'INSERT INTO user_inventory (user_id, item_id, item_name, item_type) VALUES (?, ?, ?, ?)',
            (user_id, item_id, item_name, item_type)
        )
        self.conn.commit()

    def equip_item(self, user_id, item_id):
        """Equip an item for user"""
        # Unequip all items first
        self.conn.execute(
            'UPDATE user_inventory SET is_equipped = 0 WHERE user_id = ?',
            (user_id,)
        )
        # Equip the selected item
        self.conn.execute(
            'UPDATE user_inventory SET is_equipped = 1 WHERE user_id = ? AND item_id = ?',
            (user_id, item_id)
        )
        self.conn.commit()

    def get_leaderboard(self, limit=10):
        """Get global leaderboard"""
        return self.conn.execute('''
            SELECT user_id, first_name, level, xp, daily_streak, coins 
            FROM users ORDER BY xp DESC LIMIT ?
        ''', (limit,)).fetchall()

    def get_user_rank(self, user_id):
        """Get user's global rank"""
        result = self.conn.execute('''
            SELECT COUNT(*) + 1 FROM users WHERE xp > (SELECT xp FROM users WHERE user_id = ?)
        ''', (user_id,)).fetchone()
        return result[0] if result else 1

    def close(self):
        """Close database connection"""
        self.conn.close()

# Initialize database and add missing columns
def initialize_database():
    db = Database()
    db.add_missing_columns()
    return db

if __name__ == '__main__':
    # Initialize the database when run directly
    db = initialize_database()
    print("🎯 Enhanced Meta-Game Database Ready!")
    print("✅ All tables created with required columns")
    print("✅ Milestone quests inserted")
    print("✅ Missing columns added (if any)")
    db.close()