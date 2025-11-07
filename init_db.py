import sqlite3

def init_database():
    """
    Инициирует базу данных:
    Таблицы: Пользователи, вопросы, наказания.
    Связь многие ко многим между таблицей пользователи и вопросы, что бы исключить повторение вопросов для пользователей.
    """
    try:
        con = sqlite3.connect('db.sqlite3')
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY,
                text TEXT NOT NULL,
                answer VARCHAR(100) NOT NULL,
                is_available BOOLEAN DEFAULT FALSE,
                author VARCHAR(255)
            )
            """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS punishments (
                id INTEGER PRIMARY KEY,
                text TEXT NOT NULL,
                is_available BOOLEAN DEFAULT FALSE,
                author VARCHAR(255)
            )
            """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id BIGINT PRIMARY KEY,
                name VARCHAR(50) NOT NULL,
                admin BOOLEAN DEFAULT FALSE
                )
            """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS user_questions (
                user_id BIGINT,
                question_id INTEGER,
                PRIMARY KEY (user_id, question_id),
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (question_id) REFERENCES questions(id)
                )
            """)
        con.commit()
        print("База успешно инициализирована")
    
    except sqlite3.Error as e:
        print(f'Ошибка при создании базы данных: {e}')
    
    finally:
        if con:
            con.close()

if __name__== '__main__':
    init_database()