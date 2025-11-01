import sqlite3


class ManagerDB:
    def __init__(self, db_path='db.sqlite3'):
        self.db_path = db_path

    def get_connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = sqlite3.Row
        return conn

    def add_user(self, user_id, name):
        """Добавляет пользователя в базу данных"""
        with self.get_connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR IGNORE INTO users (id, name) VALUES (?, ?)",
                (user_id, name)
            )
            conn.commit()

    def add_question(self, text, answer):
        """Добавляет вопрос в базу данных"""
        with self.get_connect() as conn:
            cursor = conn.cursor()
                        
            cursor.execute(
                "INSERT INTO questions (text, answer) VALUES (?, ?)",
                (text, answer)
            )
            conn.commit()
            return 'Вопрос будет добавлен после проверки администратором'        

    def add_punishment(self, text):
        """Добавляет наказание в базу данных"""
        with self.get_connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO punishments (text) VALUES (?)",
                (text,)
            )
            conn.commit()
            return 'Наказание будет добавлено после проверки администратором'

    def get_random_questions(self, count=5, exclude_user_ids=None):
        """Возвращает список вопросов и ответов (по умолчанию 5)"""
        with self.get_connect() as conn:
            cursor = conn.cursor()
            if exclude_user_ids:
                query = '''
                SELECT * FROM questions
                WHERE is_available = TRUE
                AND id NOT IN (
                    SELECT DISTINCT question_id FROM user_questions
                    WHERE user_id IN ({})
                )
                ORDER BY RANDOM() LIMIT ?
                '''.format(','.join('?'*len(exclude_user_ids)))
                params = exclude_user_ids + [count]
            else:
                query = 'SELECT * FROM questions WHERE is_available = TRUE ORDER BY RANDOM() LIMIT ?'
                params = [count]

            cursor.execute(query, params)
            return cursor.fetchall()

    def get_random_punishment(self, count=5):
        """Возвращает список вопросов (по умолчанию 5)"""
        with self.get_connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM punishments WHERE is_available = TRUE ORDER BY RANDOM() LIMIT ?",
                (count,)
            )
            return cursor.fetchall()

class Users:
    pass

class GameSession:
    pass