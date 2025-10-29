import logging
import sqlite3
from datetime import datetime, timedelta
import random
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# 🔑 PUT YOUR BOT TOKEN HERE 🔑
BOT_TOKEN = "7407375311:AAFWdKGekkxDqO0M960J1alIHKUiYbXEcsI" # Replace with your actual bot token

class FunMetaGame:
    def __init__(self):
        self.setup_database()
        self.achievement_messages = {
            "first_message": "🎉 You've taken your first step! The adventure begins!",
            "streak_3": "🔥 3-Day Streak! You're on fire!",
            "streak_7": "⚡ 7-Day Streak! Unstoppable!",
            "streak_30": "🏆 30-Day Streak! Legendary status!",
            "level_5": "⭐ Level 5! You're getting the hang of this!",
            "level_10": "🌟 Level 10! Meta-Game Master!",
            "gif_lover": "🎬 GIF Master! You speak in moving pictures!",
            "early_bird": "🐦 Early Bird! The day is yours!",
            "night_owl": "🦉 Night Owl! The night is young!",
            "social_butterfly": "🦋 Social Butterfly! Everyone loves chatting with you!"
        }
    
    def setup_database(self):
        """Initialize the SQLite database with enhanced tables"""
        self.conn = sqlite3.connect('metagame_fun.db', check_same_thread=False)
        
        # Users table with more stats
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                xp INTEGER DEFAULT 0,
                level INTEGER DEFAULT 1,
                daily_streak INTEGER DEFAULT 0,
                total_messages INTEGER DEFAULT 0,
                last_active DATE,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_streak_check DATE
            )
        ''')
        
        # Enhanced quests table
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS quests (
                quest_id INTEGER PRIMARY KEY,
                name TEXT,
                description TEXT,
                quest_type TEXT,
                target_value INTEGER,
                xp_reward INTEGER,
                is_daily BOOLEAN DEFAULT 0,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # User achievements table
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS user_achievements (
                user_id INTEGER,
                achievement_key TEXT,
                earned_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, achievement_key)
            )
        ''')
        
        # User daily progress
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS user_daily_progress (
                user_id INTEGER,
                date DATE,
                messages_sent INTEGER DEFAULT 0,
                chats_used INTEGER DEFAULT 0,
                gifs_sent INTEGER DEFAULT 0,
                photos_sent INTEGER DEFAULT 0,
                PRIMARY KEY (user_id, date)
            )
        ''')
        
        # Insert fun quests
        fun_quests = [
            # Daily Quests
            (1, "Morning Person", "Send your first message before 9 AM", "time_based", 1, 50, 1),
            (2, "Night Owl", "Send a message after 10 PM", "time_based", 1, 50, 1),
            (3, "Social Butterfly", "Message in 3 different chats today", "chat_count", 3, 100, 1),
            (4, "Chat Enthusiast", "Send 10 messages today", "message_count", 10, 75, 1),
            (5, "GIF Lover", "Send a GIF today", "content_type", 1, 30, 1),
            (6, "Photographer", "Send a photo today", "content_type", 1, 30, 1),
            (7, "Voice Message", "Send a voice message", "content_type", 1, 40, 1),
            
            # Milestone Quests
            (8, "First Steps", "Send your first message ever", "first_message", 1, 100, 0),
            (9, "Streak Builder", "Maintain a 3-day streak", "streak", 3, 150, 0),
            (10, "Weekend Warrior", "Be active on both Saturday and Sunday", "weekend", 2, 200, 0),
            (11, "Chat Explorer", "Message in 10 different chats total", "total_chats", 10, 300, 0),
            (12, "Message Master", "Send 100 total messages", "total_messages", 100, 500, 0)
        ]
        
        for quest in fun_quests:
            self.conn.execute('''
                INSERT OR IGNORE INTO quests 
                (quest_id, name, description, quest_type, target_value, xp_reward, is_daily)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', quest)
        
        self.conn.commit()
        print("✅ Enhanced database setup complete!")

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Enhanced welcome with fun visuals"""
        user = update.effective_user
        
        # Register user
        self.conn.execute('''
            INSERT OR REPLACE INTO users 
            (user_id, username, first_name, last_active, last_streak_check)
            VALUES (?, ?, ?, DATE('now'), DATE('now'))
        ''', (user.id, user.username, user.first_name))
        self.conn.commit()
        
        welcome_text = f"""
🎮 *Welcome to Meta-Game, {user.first_name}!* 

I'll turn your everyday messaging into a *fun adventure!* 

✨ *Here's how it works:*
• Just chat normally like you always do
• Complete quests and earn XP automatically  
• Level up and unlock achievements
• Compete with friends (coming soon!)

🎯 *Today's Quests:*
🐦 *Morning Person* - Message before 9 AM (+50 XP)
🦉 *Night Owl* - Message after 10 PM (+50 XP)  
🦋 *Social Butterfly* - 3 different chats (+100 XP)
💬 *Chat Enthusiast* - 10 messages (+75 XP)
🎬 *GIF Lover* - Send a GIF (+30 XP)
📸 *Photographer* - Send a photo (+30 XP)

*Use these commands:*
/stats - See your progress  
/quests - View all quests
/daily - Check today's progress

*Happy messaging! Let the games begin!* 🎉
        """
        await update.message.reply_text(welcome_text, parse_mode='Markdown')
        print(f"✅ User {user.first_name} started the bot!")

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Enhanced message handler with fun interactions"""
        user = update.effective_user
        message = update.message
        
        print(f"📨 Message from {user.first_name}: {message.text[:50] if message.text else 'Media message'}")
        
        # Update user activity and streaks
        await self.update_streak_and_activity(user.id, update)
        
        # Update daily progress
        await self.update_daily_progress(user.id, message, update)
        
        # Check for quest completions
        await self.check_quests(user.id, message, update)
        
        # Check for level ups
        await self.check_level_up(user.id, update)
        
        # Random fun reactions (5% chance)
        if random.random() < 0.05:
            await self.send_fun_reaction(update)

    async def update_streak_and_activity(self, user_id, update: Update):
        """Update user streak with fun notifications"""
        user_data = self.conn.execute(
            'SELECT last_streak_check, daily_streak, level FROM users WHERE user_id = ?', 
            (user_id,)
        ).fetchone()
        
        if user_data:
            last_check, streak, level = user_data
            today = datetime.now().date()
            
            if last_check:
                last_check_date = datetime.strptime(last_check, '%Y-%m-%d').date()
                days_diff = (today - last_check_date).days
                
                if days_diff == 1:  # Consecutive day
                    new_streak = streak + 1
                    # 🎉 STREAK BONUSES!
                    if new_streak == 3:
                        await self.give_achievement(user_id, "streak_3", update)
                        await update.message.reply_text("🔥 *3-Day Streak!* You're on fire! +50 XP bonus!", parse_mode='Markdown')
                        self.conn.execute('UPDATE users SET xp = xp + 50 WHERE user_id = ?', (user_id,))
                    elif new_streak == 7:
                        await self.give_achievement(user_id, "streak_7", update)
                        await update.message.reply_text("⚡ *7-Day Streak!* Unstoppable! +100 XP bonus!", parse_mode='Markdown')
                        self.conn.execute('UPDATE users SET xp = xp + 100 WHERE user_id = ?', (user_id,))
                    elif new_streak == 30:
                        await self.give_achievement(user_id, "streak_30", update)
                        await update.message.reply_text("🏆 *30-Day Streak!* LEGENDARY! +500 XP bonus!", parse_mode='Markdown')
                        self.conn.execute('UPDATE users SET xp = xp + 500 WHERE user_id = ?', (user_id,))
                    
                    self.conn.execute(
                        'UPDATE users SET daily_streak = ?, last_streak_check = DATE("now") WHERE user_id = ?', 
                        (new_streak, user_id)
                    )
                elif days_diff > 1:  # Broken streak
                    await update.message.reply_text("💔 *Streak broken!* But every new day is a fresh start! 🔄")
                    self.conn.execute(
                        'UPDATE users SET daily_streak = 1, last_streak_check = DATE("now") WHERE user_id = ?', 
                        (user_id,)
                    )
            
            # Update last active
            self.conn.execute(
                'UPDATE users SET last_active = DATETIME("now"), total_messages = total_messages + 1 WHERE user_id = ?', 
                (user_id,)
            )
            self.conn.commit()

    async def update_daily_progress(self, user_id, message, update: Update):
        """Track daily user activity"""
        today = datetime.now().date()
        
        # Get or create daily progress
        progress = self.conn.execute(
            'SELECT * FROM user_daily_progress WHERE user_id = ? AND date = ?',
            (user_id, today)
        ).fetchone()
        
        if not progress:
            self.conn.execute(
                'INSERT INTO user_daily_progress (user_id, date, messages_sent, chats_used) VALUES (?, ?, 1, ?)',
                (user_id, today, 1 if message.chat_id else 0)
            )
        else:
            # Update existing progress
            self.conn.execute(
                'UPDATE user_daily_progress SET messages_sent = messages_sent + 1 WHERE user_id = ? AND date = ?',
                (user_id, today)
            )
        
        # Track content types
        if message.animation:  # GIF
            self.conn.execute(
                'UPDATE user_daily_progress SET gifs_sent = gifs_sent + 1 WHERE user_id = ? AND date = ?',
                (user_id, today)
            )
        elif message.photo:  # Photo
            self.conn.execute(
                'UPDATE user_daily_progress SET photos_sent = photos_sent + 1 WHERE user_id = ? AND date = ?',
                (user_id, today)
            )
        
        self.conn.commit()

    async def check_quests(self, user_id, message, update: Update):
        """Check and complete quests with fun rewards"""
        today = datetime.now()
        current_hour = today.hour
        
        # Check time-based quests
        if current_hour < 9:  # Morning Person (before 9 AM)
            await self.complete_quest(user_id, "Morning Person", 50, update)
        
        if current_hour >= 22:  # Night Owl (after 10 PM)
            await self.complete_quest(user_id, "Night Owl", 50, update)
        
        # Check content-based quests
        if message.animation:  # GIF
            await self.complete_quest(user_id, "GIF Lover", 30, update)
            await self.give_achievement(user_id, "gif_lover", update)
        
        if message.photo:  # Photo
            await self.complete_quest(user_id, "Photographer", 30, update)
        
        if message.voice:  # Voice message
            await self.complete_quest(user_id, "Voice Message", 40, update)
        
        # Check first message
        user_xp = self.conn.execute(
            'SELECT xp FROM users WHERE user_id = ?', (user_id,)
        ).fetchone()
        
        if user_xp and user_xp[0] <= 100:  # Likely first message
            await self.complete_quest(user_id, "First Steps", 100, update)
            await self.give_achievement(user_id, "first_message", update)

    async def complete_quest(self, user_id, quest_name, xp_reward, update: Update):
        """Complete a quest with fun celebration"""
        # Check if already completed today (for daily quests)
        today = datetime.now().date()
        quest_data = self.conn.execute(
            'SELECT quest_id, is_daily FROM quests WHERE name = ?', (quest_name,)
        ).fetchone()
        
        if quest_data:
            quest_id, is_daily = quest_data
            
            if is_daily:
                # Check if completed today
                completed_today = self.conn.execute('''
                    SELECT 1 FROM user_daily_progress 
                    WHERE user_id = ? AND date = ? AND completed_quests LIKE ?
                ''', (user_id, today, f'%{quest_id}%')).fetchone()
                
                if completed_today:
                    return  # Already completed today
            
            # Award XP
            self.conn.execute(
                'UPDATE users SET xp = xp + ? WHERE user_id = ?', 
                (xp_reward, user_id)
            )
            
            # Mark as completed for daily quests
            if is_daily:
                self.conn.execute('''
                    UPDATE user_daily_progress 
                    SET completed_quests = COALESCE(completed_quests, '') || ?
                    WHERE user_id = ? AND date = ?
                ''', (f'{quest_id},', user_id, today))
            
            self.conn.commit()
            
            # Fun celebration message
            celebrations = [
                f"🎉 *Quest Complete: {quest_name}!* \n+{xp_reward} XP! Keep rocking! 🚀",
                f"🏆 *Achievement Unlocked!* \n{quest_name} - +{xp_reward} XP! Amazing! 🌟",
                f"⭐ *You did it!* \n{quest_name} completed! +{xp_reward} XP! 🎯",
                f"✨ *Quest Master!* \n{quest_name} - +{xp_reward} XP! You're incredible! 💫"
            ]
            
            await update.message.reply_text(
                random.choice(celebrations), 
                parse_mode='Markdown'
            )

    async def check_level_up(self, user_id, update: Update):
        """Check for level ups with exciting notifications"""
        user_data = self.conn.execute(
            'SELECT xp, level FROM users WHERE user_id = ?', (user_id,)
        ).fetchone()
        
        if user_data:
            xp, old_level = user_data
            new_level = (xp // 100) + 1
            
            if new_level > old_level:
                # Update level
                self.conn.execute(
                    'UPDATE users SET level = ? WHERE user_id = ?', 
                    (new_level, user_id)
                )
                self.conn.commit()
                
                # Level up achievements
                if new_level == 5:
                    await self.give_achievement(user_id, "level_5", update)
                elif new_level == 10:
                    await self.give_achievement(user_id, "level_10", update)
                
                # Fun level up messages
                level_messages = [
                    f"🎊 *LEVEL UP!* 🎊\nYou're now Level *{new_level}*! Incredible work! 🏆",
                    f"🚀 *PROMOTION!* 🚀\nWelcome to Level *{new_level}*! The adventure continues! 🌠",
                    f"⭐ *NEW RANK!* ⭐\nLevel *{new_level}* unlocked! You're amazing! 💫",
                    f"🏅 *RANK UP!* 🏅\nCongratulations on reaching Level *{new_level}*! 🎯"
                ]
                
                await update.message.reply_text(
                    random.choice(level_messages),
                    parse_mode='Markdown'
                )

    async def give_achievement(self, user_id, achievement_key, update: Update):
        """Award special achievements"""
        # Check if already earned
        existing = self.conn.execute(
            'SELECT 1 FROM user_achievements WHERE user_id = ? AND achievement_key = ?',
            (user_id, achievement_key)
        ).fetchone()
        
        if not existing:
            self.conn.execute(
                'INSERT INTO user_achievements (user_id, achievement_key) VALUES (?, ?)',
                (user_id, achievement_key)
            )
            self.conn.commit()
            
            # Send achievement message
            message = self.achievement_messages.get(achievement_key, "🎉 Achievement unlocked!")
            await update.message.reply_text(f"🏅 *ACHIEVEMENT!* 🏅\n{message}")

    async def send_fun_reaction(self, update: Update):
        """Send random fun reactions to keep users engaged"""
        fun_reactions = [
            "💫 You're doing great! Keep those messages coming!",
            "🎯 Wow, you're on a roll!",
            "✨ Your chatting skills are impressive!",
            "🚀 So much activity! I love it!",
            "🌟 You're becoming a Meta-Game legend!",
            "💖 Your energy is contagious!",
            "🎊 Every message brings you closer to greatness!",
            "🔥 You're unstoppable today!"
        ]
        
        # 20% chance to send a fun reaction when triggered
        if random.random() < 0.2:
            await update.message.reply_text(random.choice(fun_reactions))

    async def show_stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Enhanced stats with visual progress"""
        user = update.effective_user
        user_data = self.conn.execute('''
            SELECT first_name, xp, level, daily_streak, total_messages, 
                   (SELECT COUNT(*) FROM user_achievements WHERE user_id = users.user_id) as achievement_count
            FROM users WHERE user_id = ?
        ''', (user.id,)).fetchone()
        
        if user_data:
            first_name, xp, level, streak, total_msgs, achievements = user_data
            
            # Calculate progress to next level
            current_level_xp = xp % 100
            xp_needed = 100 - current_level_xp
            
            # Fun level titles
            level_titles = {
                1: "🌱 Beginner", 2: "📚 Learner", 3: "💫 Active", 
                4: "🔥 Regular", 5: "⭐ Star", 6: "🚀 Pro", 
                7: "🏆 Expert", 8: "🎯 Master", 9: "👑 Champion",
                10: "💎 Legend"
            }
            title = level_titles.get(level, f"Level {level}")
            
            # Create visual XP bar
            xp_percentage = min(100, (current_level_xp / 100) * 100)
            bars = int(xp_percentage / 10)
            xp_bar = "🔵" * bars + "⚪" * (10 - bars)
            
            stats_text = f"""
📊 *{first_name}'s Meta-Game Stats*

{title} *• Level {level}*
{xp_bar}
*{current_level_xp}/100 XP* to next level ({xp_needed} needed)

📈 *Current Streak:* {streak} days 🔥
💬 *Total Messages:* {total_msgs}
🏅 *Achievements:* {achievements} unlocked

*Keep chatting to unlock more!* 🚀
            """
        else:
            stats_text = "Send /start to begin your Meta-Game journey!"
        
        await update.message.reply_text(stats_text, parse_mode='Markdown')

    async def show_quests(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show available quests with progress"""
        user = update.effective_user
        today = datetime.now().date()
        
        quests = self.conn.execute('''
            SELECT q.name, q.description, q.xp_reward, q.is_daily,
                   udp.messages_sent, udp.chats_used, udp.gifs_sent, udp.photos_sent
            FROM quests q
            LEFT JOIN user_daily_progress udp ON udp.user_id = ? AND udp.date = ?
            WHERE q.is_active = 1
            ORDER BY q.is_daily DESC, q.xp_reward DESC
        ''', (user.id, today)).fetchall()
        
        if not quests:
            await update.message.reply_text("Send a message first to see your quests!")
            return
        
        quests_text = "🎯 *Your Quests*\n\n"
        
        daily_quests = "📅 *Daily Quests:*\n"
        milestone_quests = "🏆 *Milestone Quests:*\n"
        
        for quest in quests:
            name, description, xp_reward, is_daily, messages, chats, gifs, photos = quest
            
            # Simple progress calculation (you can enhance this)
            progress = "🟢 Ready"  # Placeholder
            
            quest_line = f"• *{name}* - {description} (+{xp_reward} XP) {progress}\n"
            
            if is_daily:
                daily_quests += quest_line
            else:
                milestone_quests += quest_line
        
        quests_text = f"{daily_quests}\n{milestone_quests}\n*Just chat normally to complete quests!* 💬"
        await update.message.reply_text(quests_text, parse_mode='Markdown')

    async def show_daily(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show today's progress"""
        user = update.effective_user
        today = datetime.now().date()
        
        progress = self.conn.execute('''
            SELECT messages_sent, chats_used, gifs_sent, photos_sent
            FROM user_daily_progress 
            WHERE user_id = ? AND date = ?
        ''', (user.id, today)).fetchone()
        
        if progress:
            messages, chats, gifs, photos = progress
            
            daily_text = f"""
📊 *Today's Progress* ({today.strftime('%b %d')})

💬 Messages: {messages}
👥 Different chats: {chats}
🎬 GIFs sent: {gifs}
📸 Photos sent: {photos}

*Keep going! You're doing amazing!* 🌟
            """
        else:
            daily_text = "Send your first message today to start tracking your progress! 💬"
        
        await update.message.reply_text(daily_text, parse_mode='Markdown')

    def run(self):
        """Start the enhanced bot"""
        print("🎮 Starting Enhanced Meta-Game Bot...")
        print("✨ Features: Streaks, Achievements, Fun Reactions, Visual Progress!")
        
        if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
            print("❌ ERROR: Please replace 'YOUR_BOT_TOKEN_HERE' with your actual bot token!")
            return
        
        try:
            application = Application.builder().token(BOT_TOKEN).build()
            
            # Add enhanced handlers
            application.add_handler(CommandHandler("start", self.start))
            application.add_handler(CommandHandler("stats", self.show_stats))
            application.add_handler(CommandHandler("quests", self.show_quests))
            application.add_handler(CommandHandler("daily", self.show_daily))
            application.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, self.handle_message))
            
            print("✅ Enhanced bot is starting...")
            print("🎯 Available commands: /start, /stats, /quests, /daily")
            application.run_polling()
            
        except Exception as e:
            print(f"❌ Error starting bot: {e}")

if __name__ == '__main__':
    bot = FunMetaGame()
    bot.run()