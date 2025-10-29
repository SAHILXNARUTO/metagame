from datetime import datetime, time
import sqlite3

class QuestManager:
    def __init__(self, db):
        self.db = db
        self.initialize_quests()
    
    def initialize_quests(self):
        basic_quests = [
            # Daily Quests
            (1, "Early Bird", "Send your first message before 8 AM", "time_based", 1, 50),
            (2, "Night Owl", "Send a message after 11 PM", "time_based", 1, 50),
            (3, "Social Butterfly", "Message in 3 different chats today", "chat_count", 3, 100),
            (4, "Express Yourself", "Send a GIF today", "content_type", 1, 30),
            (5, "Chatty", "Send 10 messages today", "message_count", 10, 80),
            
            # Milestone Quests
            (6, "First Steps", "Send your first message", "first_message", 1, 100),
            (7, "Weekend Warrior", "Be active on both Saturday and Sunday", "weekend_activity", 2, 150),
            (8, "Streak Master", "Maintain a 3-day streak", "streak", 3, 200)
        ]
        
        for quest in basic_quests:
            self.db.conn.execute('''
                INSERT OR IGNORE INTO quests (quest_id, name, description, quest_type, target_value, xp_reward)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', quest)
        
        self.db.conn.commit()
    
    def check_quest_completion(self, user_id, message_data):
        """Check if user completed any quests based on message activity"""
        completed_quests = []
        
        # Get active quests for user
        quests = self.db.conn.execute('''
            SELECT q.*, uq.progress 
            FROM quests q 
            LEFT JOIN user_quests uq ON q.quest_id = uq.quest_id AND uq.user_id = ?
            WHERE q.is_active = 1 AND (uq.completed = 0 OR uq.completed IS NULL)
        ''', (user_id,)).fetchall()
        
        for quest in quests:
            quest_id, name, description, quest_type, target_value, xp_reward, progress = quest
            
            new_progress = progress + 1 if progress else 1
            
            # Check if quest is completed
            if new_progress >= target_value:
                # Award XP and mark complete
                self.db.conn.execute('''
                    INSERT OR REPLACE INTO user_quests (user_id, quest_id, progress, completed, completed_at)
                    VALUES (?, ?, ?, 1, CURRENT_TIMESTAMP)
                ''', (user_id, quest_id, new_progress))
                
                # Update user XP
                self.db.conn.execute('''
                    UPDATE users SET xp = xp + ? WHERE user_id = ?
                ''', (xp_reward, user_id))
                
                completed_quests.append({
                    'name': name,
                    'xp': xp_reward,
                    'description': description
                })
            else:
                # Update progress
                self.db.conn.execute('''
                    INSERT OR REPLACE INTO user_quests (user_id, quest_id, progress, completed)
                    VALUES (?, ?, ?, 0)
                ''', (user_id, quest_id, new_progress))
        
        self.db.conn.commit()
        return completed_quests