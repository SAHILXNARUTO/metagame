import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import os

from database import Database
from users import UserManager
from quests import QuestManager

# Enable logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

class MetaGameBot:
    def __init__(self):
        self.db = Database()
        self.user_manager = UserManager(self.db)
        self.quest_manager = QuestManager(self.db)
        self.token = os.getenv('7407375311:AAFWdKGekkxDqO0M960J1alIHKUiYbXEcsI')  # Set this in environment variables
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Send welcome message when the command /start is issued."""
        user = update.effective_user
        self.user_manager.register_user(user.id, user.username, user.first_name)
        
        welcome_text = f"""
🎮 Welcome to Meta-Game, {user.first_name}!

I'll turn your everyday messaging into a fun game! Just use Telegram normally and I'll track your progress.

**Your Quests:**
- Early Bird: Message before 8 AM
- Night Owl: Message after 11 PM  
- Social Butterfly: Message in different chats
- Express Yourself: Send GIFs, photos, voice messages

Use /stats to see your progress!
Use /quests to see available quests!

Happy messaging! 🎉
        """
        await update.message.reply_text(welcome_text)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle all incoming messages and check for quest completion."""
        user = update.effective_user
        message = update.message
        
        # Update user streak
        streak = self.user_manager.update_streak(user.id)
        
        # Prepare message data for quest checking
        message_data = {
            'timestamp': message.date,
            'chat_id': message.chat_id,
            'has_gif': bool(message.animation),
            'has_photo': bool(message.photo),
            'has_voice': bool(message.voice),
            'text': message.text
        }
        
        # Check quest completion
        completed_quests = self.quest_manager.check_quest_completion(user.id, message_data)
        
        # Notify user of completed quests
        for quest in completed_quests:
            congrat_message = f"""
🎉 Quest Complete: {quest['name']}!
{quest['description']}
+{quest['xp']} XP earned!

Keep going! 🚀
            """
            await update.message.reply_text(congrat_message)
        
        # Check for level up
        user_stats = self.user_manager.get_user_stats(user.id)
        old_level = user_stats['level'] if user_stats else 1
        new_level = self.calculate_level(user_stats['xp'] if user_stats else 0)
        
        if new_level > old_level:
            await update.message.reply_text(f"🏆 LEVEL UP! You're now Level {new_level}! Amazing work!")
    
    def calculate_level(self, xp):
        """Calculate user level based on XP"""
        return max(1, (xp // 100) + 1)
    
    async def show_stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show user statistics"""
        user = update.effective_user
        stats = self.user_manager.get_user_stats(user.id)
        
        if stats:
            stats_text = f"""
📊 Your Meta-Game Stats:

👤 {stats['first_name']}
⭐ Level: {stats['level']}
💫 XP: {stats['xp']}
🔥 Streak: {stats['daily_streak']} days
✅ Quests Completed: {stats['completed_quests']}
🎖️ Badges: {stats['badge_count']}

Keep the momentum going! 💪
            """
        else:
            stats_text = "You're not registered yet! Send /start to begin your Meta-Game journey!"
        
        await update.message.reply_text(stats_text)
    
    async def show_quests(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show available quests"""
        quests = self.db.conn.execute('''
            SELECT q.name, q.description, q.xp_reward, 
                   uq.completed, uq.progress, q.target_value
            FROM quests q
            LEFT JOIN user_quests uq ON q.quest_id = uq.quest_id AND uq.user_id = ?
            WHERE q.is_active = 1
            ORDER BY uq.completed, q.xp_reward DESC
        ''', (update.effective_user.id,)).fetchall()
        
        quests_text = "🎯 Available Quests:\n\n"
        
        for quest in quests:
            name, description, xp_reward, completed, progress, target = quest
            status = "✅ COMPLETED" if completed else f"📝 {progress or 0}/{target}"
            quests_text += f"**{name}**\n{description}\nXP: {xp_reward} | {status}\n\n"
        
        await update.message.reply_text(quests_text)
    
    def run(self):
        """Start the bot"""
        application = Application.builder().token(self.token).build()
        
        # Add handlers
        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(CommandHandler("stats", self.show_stats))
        application.add_handler(CommandHandler("quests", self.show_quests))
        application.add_handler(MessageHandler(filters.ALL, self.handle_message))
        
        # Start the Bot
        application.run_polling()

if __name__ == '__main__':
    bot = MetaGameBot()
    bot.run()