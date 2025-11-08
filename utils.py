import aiosqlite
import sqlite3
import re


class User:
    def __init__(self, id, name) -> None:
        self.id = id
        self.name = name
        self.asked_questions = []

class ManagerBD:
    def __init__(self, db_path='db.sqlite3') -> None:
        self.db_path = db_path

    def validate_text(self, text: str, max_length=1000) -> str:
        """Проверяет текст на безопасность"""
        if not text or len(text.strip()) == 0:
            raise ValueError("Текст не может быть пустым")
        
        if len(text) > max_length:
            raise ValueError(f"Текс слишком длинный (максимум {max_length} символов)")
        
        dangerous_patterns = [
            r';.*--', r'DROP ', r'DELETE ', r'UPDATE ', r'INSERT ', 
            r'SELECT ', r'UNION ', r'OR \d+=\d+', r'/\*.*\*/'
        ]

        for pattern in dangerous_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                raise ValueError("Обнаружены запрещённые символы")
            
        return text.strip()
    
    async def get_connect(self) -> aiosqlite.Connection:
        """Подключение к БД"""
        conn = await aiosqlite.connect(self.db_path)
        await conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = aiosqlite.Row
        return conn

    async def get_random_questions(self, count=5, exclude_questions=None) -> list:
        async with await self.get_connect() as conn:
            if exclude_questions:
                placeholders = ','.join('?' * len(exclude_questions))
                query = f'''
                SELECT * FROM questions
                WHERE is_available = TRUE
                AND id NOT IN ({placeholders})
                ORDER BY RANDOM() LIMIT?
                '''
                params = exclude_questions + [count]
            else:
                query = 'SELECT * FROM questions WHERE is_available = TRUE ORDER BY RANDOM() LIMIT ?'
                params = [count]
            
            cursor = await conn.execute(query, params)
            rows = await cursor.fetchall()
            return list(rows)

    async def get_random_punishments(self, count=5) -> list:
        async with await self.get_connect() as conn:
            cursor = await conn.execute(
                "SELECT * FROM punishments WHERE is_available = TRUE ORDER BY RANDOM() LIMIT ?",
                (count,)
            )
            row = await cursor.fetchall()
            return list(row)

    async def add_user_in_db(self, user: User):
        async with await self.get_connect() as conn:
            await conn.execute(
                "INSERT OR IGNORE INTO user (id, name) VALUeS (?, ?)",
                (user.id, user.name)
            )
            await conn.commit()

    async def get_user_from_db(self, user_id) -> User|None:
        async with await self.get_connect() as conn:
            query = """
            SELECT 
                u.id, 
                u.name,
                GROUP_CONCAT(uq.question_id) as question_ids
            FROM users u
            LEFT JOIN user_questions uq ON u.id = uq.user_id
            WHERE u.id = ?
            GROUP BY u.id
            """
            cursor = await conn.execute(query, (user_id,))
            row = await cursor.fetchone()

            if not row:
                return None
            
            user = User(row['id'], row['name'])

            if row['question_ids']:
                user.asked_questions = [int(q_id) for q_id in row['question_ids'].split(',')]
            else:
                user.asked_questions = []
            return user

    async def get_or_create_user(self, user_id, username) -> User:
        """Получает пользователя, если нет - создает и возвращает"""
        # Сначала пытаемся получить
        existing_user = await self.get_user_from_db(user_id)
        if existing_user:
            return existing_user
        
        # Если нет - создаем
        new_user = User(user_id, username)
        await self.add_user_in_db(new_user)
        
        # Возвращаем нового пользователя (без истории вопросов)
        return new_user

    async def add_questions_to_users(self, user_ids: list, question_id: int):
        async with await self.get_connect() as conn:
            values = [(user_id, question_id) for user_id in user_ids]
            await conn.executemany(
                'INSERT OR IGNORE INTO user_questions (user_id, question_id) VALUES (?, ?)',
                values
            )
            await conn.commit()

    def add_question(self, text, answer, user: User):
        try:
            safe_text = self.validate_text(text, max_length=2000)
            safe_answer = self.validate_text(answer, max_length=200)
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO questions (text, answer, author) VALUES (?, ?, ?)",
                (safe_text, safe_answer, user.id)
            )

            conn.commit()
            conn.close()
            return 'Вопрос будет добавлен после проверки администратором'
        
        except ValueError as e:
            return f'Ошибка: {e}'
        except Exception as e:
            return f'Ошибка базы данных: {e}'
        
    def add_punishment(self, text, user: User):
        try:
            safe_text = self.validate_text(text, max_length=1000)

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO punishments (text, author) VALUES (?, ?)",
                (safe_text, user.id)
            )
            return 'Наказание будет добавлено после проверки администратором'
        
        except ValueError as e:
            return f'Ошибка: {e}'
        except Exception as e:
            return f'Ошибка базы данных: {e}'
