import os

# Bot configuration
class Config:
    TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')
    
    # Quest configurations
    QUEST_RESET_TIME = "00:00"  # Daily reset time
    MAX_STREAK = 365
    
    # XP calculations
    BASE_XP_PER_MESSAGE = 1
    LEVEL_UP_XP = 100