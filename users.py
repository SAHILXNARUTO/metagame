from datetime import datetime

class UserManager:
    def __init__(self, db):
        self.db = db
    
    def register_user(self, user_id, username, first_name):
        """Register a new user or update existing one"""
        self.db.conn.execute('''
            INSERT OR REPLACE INTO users (user_id, username, first_name, last_active)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ''', (user_id, username, first_name))
        self.db.conn.commit()
    
    def update_streak(self, user_id):
        """Update daily streak for user"""
        user = self.db.conn.execute(
            'SELECT last_active, daily_streak FROM users WHERE user_id = ?', 
            (user_id,)
        ).fetchone()
        
        if user:
            last_active, streak = user
            today = datetime.now().date()
            
            if last_active:
                last_active_date = datetime.strptime(last_active, '%Y-%m-%d').date()
                days_diff = (today - last_active_date).days
                
                if days_diff == 1:  # Consecutive day
                    new_streak = streak + 1
                elif days_diff == 0:  # Same day
                    new_streak = streak
                else:  # Broken streak
                    new_streak = 1
            else:
                new_streak = 1
            
            # Update user
            self.db.conn.execute('''
                UPDATE users SET daily_streak = ?, last_active = DATE('now') 
                WHERE user_id = ?
            ''', (new_streak, user_id))
            self.db.conn.commit()
            
            return new_streak
        
        return 0
    
    def get_user_stats(self, user_id):
        """Get comprehensive user statistics"""
        user = self.db.conn.execute('''
            SELECT u.*, 
                   (SELECT COUNT(*) FROM user_quests WHERE user_id = u.user_id AND completed = 1) as completed_quests,
                   (SELECT COUNT(DISTINCT badge_id) FROM user_badges WHERE user_id = u.user_id) as badge_count
            FROM users u 
            WHERE u.user_id = ?
        ''', (user_id,)).fetchone()
        
        return user