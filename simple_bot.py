import logging
import sqlite3
from datetime import datetime
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Set up logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# 🔑 PUT YOUR BOT TOKEN HERE 🔑
BOT_TOKEN = "7407375311:AAFWdKGekkxDqO0M960J1alIHKUiYbXEcsI"  # Replace with your actual bot token

class SimpleMetaGame:
    def __init__(self):
        self.setup_database()
    
    def setup_database(self):
        """Initialize the SQLite database"""
        self.conn = sqlite3.connect('metagame_simple.db', check_same_thread=False)
        
        # Create users table
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                xp INTEGER DEFAULT 0,
                level INTEGER DEFAULT 1,
                daily_streak INTEGER DEFAULT 0,
                last_active DATE,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create basic quests
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS quests (
                quest_id INTEGER PRIMARY KEY,
                name TEXT,
                description TEXT,
                xp_reward INTEGER
            )
        ''')
        
        # Insert basic quests
        basic_quests = [
            (1, "Early Bird", "Send your first message before 8 AM", 50),
            (2, "First Message", "Send your first message ever", 100),
            (3, "Chat Starter", "Send 5 messages today", 75),
            (4, "GIF Lover", "Send a GIF", 30)
        ]
        
        for quest in basic_quests:
            self.conn.execute('''
                INSERT OR IGNORE INTO quests (quest_id, name, description, xp_reward)
                VALUES (?, ?, ?, ?)
            ''', quest)
        
        self.conn.commit()
        print("✅ Database setup complete!")

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Send welcome message when command /start is issued."""
        user = update.effective_user
        
        # Register user
        self.conn.execute('''
            INSERT OR REPLACE INTO users (user_id, username, first_name, last_active)
            VALUES (?, ?, ?, DATE('now'))
        ''', (user.id, user.username, user.first_name))
        self.conn.commit()
        
        welcome_text = f"""
🎮 Welcome to Meta-Game, {user.first_name}!

I'll turn your everyday messaging into a fun game! 

**Available Quests:**
- 🐦 Early Bird: Message before 8 AM (+50 XP)
- 🎯 First Message: Send your first message (+100 XP)  
- 💬 Chat Starter: Send 5 messages today (+75 XP)
- 🎬 GIF Lover: Send a GIF (+30 XP)

Just chat normally and I'll track your progress!

Use /stats to see your progress!
        """
        await update.message.reply_text(welcome_text)
        print(f"✅ User {user.first_name} started the bot!")

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle all incoming messages."""
        user = update.effective_user
        message = update.message
        
        print(f"📨 Message from {user.first_name}: {message.text[:50] if message.text else 'Media message'}")
        
        # Check for first message quest
        user_data = self.conn.execute(
            'SELECT xp FROM users WHERE user_id = ?', (user.id,)
        ).fetchone()
        
        if user_data and user_data[0] == 0:  # First message
            await self.complete_quest(user.id, "First Message", 100, update)
        
        # Check for GIF
        if message.animation:  # GIF
            await self.complete_quest(user.id, "GIF Lover", 30, update)
        
        # Update last active
        self.conn.execute(
            'UPDATE users SET last_active = DATE("now") WHERE user_id = ?', 
            (user.id,)
        )
        self.conn.commit()

    async def complete_quest(self, user_id, quest_name, xp_reward, update: Update):
        """Complete a quest and notify user"""
        # Update user XP
        self.conn.execute(
            'UPDATE users SET xp = xp + ? WHERE user_id = ?', 
            (xp_reward, user_id)
        )
        self.conn.commit()
        
        # Send congratulations
        congrat_message = f"""
🎉 Quest Complete: {quest_name}!
+{xp_reward} XP earned!

Keep going! 🚀
        """
        await update.message.reply_text(congrat_message)
        print(f"✅ Quest completed: {quest_name} for user {user_id}")

    async def show_stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show user statistics"""
        user = update.effective_user
        user_data = self.conn.execute('''
            SELECT first_name, xp, level, daily_streak FROM users WHERE user_id = ?
        ''', (user.id,)).fetchone()
        
        if user_data:
            first_name, xp, level, streak = user_data
            level = (xp // 100) + 1  # Calculate level
            
            stats_text = f"""
📊 {first_name}'s Stats:

⭐ Level: {level}
💫 XP: {xp}
🔥 Streak: {streak} days
🎯 Next Level: {100 - (xp % 100)} XP needed

Keep chatting to level up! 💪
            """
        else:
            stats_text = "Send /start to begin your Meta-Game journey!"
        
        await update.message.reply_text(stats_text)

    def run(self):
        """Start the bot"""
        print("🤖 Starting Meta-Game Bot...")
        print(f"🔑 Token length: {len(BOT_TOKEN)} characters")
        
        if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
            print("❌ ERROR: Please replace 'YOUR_BOT_TOKEN_HERE' with your actual bot token!")
            return
        
        try:
            application = Application.builder().token(BOT_TOKEN).build()
            
            # Add handlers
            application.add_handler(CommandHandler("start", self.start))
            application.add_handler(CommandHandler("stats", self.show_stats))
            application.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, self.handle_message))
            
            print("✅ Bot is starting...")
            application.run_polling()
            
        except Exception as e:
            print(f"❌ Error starting bot: {e}")
            print("💡 Make sure you've replaced BOT_TOKEN with your actual token!")

if __name__ == '__main__':
    bot = SimpleMetaGame()
    bot.run()