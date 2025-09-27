# database.py
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import date

from config import DB_CONFIG

class Database:
    def __init__(self):
        self.conn = psycopg2.connect(**DB_CONFIG)
        self.ensure_productivity_table()
        self.ensure_user_profile()

    def ensure_productivity_table(self):
        today = date.today()
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO productivity (date, completed_count) VALUES (%s, 0) ON CONFLICT DO NOTHING;", (today,))
        self.conn.commit()

    def ensure_user_profile(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO user_profile (id, total_points, level) VALUES (1, 0, '🌱 Новичок') ON CONFLICT DO NOTHING;")
        self.conn.commit()

    def add_task(self, title, description='', color='#4A90E2', deadline=None, priority=2):
        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO tasks (title, description, color, deadline, priority, completed)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (title, description, color, deadline, priority, False))
        self.conn.commit()

    def get_tasks(self, only_active=False):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            if only_active:
                cur.execute("""
                    SELECT * FROM tasks 
                    WHERE completed = FALSE 
                    ORDER BY 
                        CASE WHEN deadline IS NOT NULL THEN deadline END ASC,
                        priority ASC,
                        created_at DESC
                """)
            else:
                cur.execute("""
                    SELECT * FROM tasks 
                    ORDER BY 
                        completed ASC,
                        CASE WHEN deadline IS NOT NULL THEN deadline END ASC,
                        priority ASC,
                        created_at DESC
                """)
            return cur.fetchall()

    def toggle_task(self, task_id, completed):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE tasks SET completed = %s, last_touched = CURRENT_TIMESTAMP WHERE id = %s", (completed, task_id))
            if completed:
                today = date.today()
                cur.execute("""
                    INSERT INTO productivity (date, completed_count)
                    VALUES (%s, 1)
                    ON CONFLICT (date)
                    DO UPDATE SET completed_count = productivity.completed_count + 1;
                """, (today,))
                self.add_points(10)
        self.conn.commit()

    def delete_task(self, task_id):
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        self.conn.commit()

    def update_task_color(self, task_id, color):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE tasks SET color = %s, last_touched = CURRENT_TIMESTAMP WHERE id = %s", (color, task_id))
        self.conn.commit()

    def update_task_touched(self, task_id):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE tasks SET last_touched = CURRENT_TIMESTAMP WHERE id = %s", (task_id,))
        self.conn.commit()

    def get_stale_tasks(self, days=7):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT * FROM tasks 
                WHERE completed = FALSE 
                AND last_touched < CURRENT_TIMESTAMP - INTERVAL '%s days'
                ORDER BY last_touched ASC
            """, (days,))
            return cur.fetchall()

    def get_weekly_stats(self):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT date, completed_count 
                FROM productivity 
                WHERE date >= CURRENT_DATE - INTERVAL '7 days'
                ORDER BY date ASC;
            """)
            return cur.fetchall()

    def log_mood(self, mood):
        today = date.today()
        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO mood_log (date, mood) 
                VALUES (%s, %s) 
                ON CONFLICT (date) DO UPDATE SET mood = EXCLUDED.mood;
            """, (today, mood))
        self.conn.commit()

    def get_today_mood(self):
        today = date.today()
        with self.conn.cursor() as cur:
            cur.execute("SELECT mood FROM mood_log WHERE date = %s", (today,))
            row = cur.fetchone()
            return row[0] if row else None

    def add_pomodoro_session(self, task_id, session_num):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO pomodoro_sessions (task_id, session_number) VALUES (%s, %s)", (task_id, session_num))
            if session_num == 4:
                cur.execute("UPDATE tasks SET completed = TRUE, last_touched = CURRENT_TIMESTAMP WHERE id = %s", (task_id,))
                today = date.today()
                cur.execute("""
                    INSERT INTO productivity (date, completed_count)
                    VALUES (%s, 1)
                    ON CONFLICT (date)
                    DO UPDATE SET completed_count = productivity.completed_count + 1;
                """, (today,))
                self.add_points(25)
        self.conn.commit()

    def get_pomodoro_count(self, task_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM pomodoro_sessions WHERE task_id = %s", (task_id,))
            return cur.fetchone()[0]

    def add_points(self, points=10):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE user_profile SET total_points = total_points + %s WHERE id = 1", (points,))
            cur.execute("SELECT total_points FROM user_profile WHERE id = 1")
            total = cur.fetchone()[0]
            level = self._get_level(total)
            cur.execute("UPDATE user_profile SET level = %s WHERE id = 1", (level,))
        self.conn.commit()

    def get_profile(self):
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM user_profile WHERE id = 1")
            return cur.fetchone()

    def _get_level(self, points):
        if points >= 500:
            return "🌟 Легенда"
        elif points >= 300:
            return "🦸 Герой"
        elif points >= 100:
            return "🚀 Продвинутый"
        else:
            return "🌱 Новичок"

    def close(self):
        self.conn.close()