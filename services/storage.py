import sqlite3

DB_PATH = 'data/tasks.db'

# ----------------------------
# Инициализация базы
# ----------------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # таблица задач
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT, -- уникальный id задачи
                user_id INTEGER NOT NULL,               -- id пользователя Telegram
                task_text TEXT NOT NULL                 -- текст задачи     
    );
""")
    
    # таблица пользователей
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY, -- id пользователя Telegram
                username TEXT,               -- ник            
                tasks_total INTEGER DEFAULT 0, -- сколько задач добавил
                tasks_done INTEGER DEFAULT 0 -- сколько выполнил
    );
""")
    
    # табилца привычек 
    cur.execute("""
        CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL, 
                habit_name TEXT NOT NULL,
                streak INTEGER DEFAULT 0 -- сколько дней подряд
    );
""")
    
    conn.commit()
    conn.close()


#! -----------------------------
#! Работа с задачами
#! -----------------------------
def add_task(user_id: int, task: str, username: str = None):
    conn = sqlite3.connect(DB_PATH)
    cur= conn.cursor()
    cur.execute(
        'INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)',
        (user_id, username or f"user_{user_id}")
    )
    cur.execute(
        'INSERT INTO tasks (user_id, task_text) VALUES (?, ?)',
        (user_id, task)
    )
    conn.commit()
    conn.close()
    


# Получение списка задач для конкретного пользователя 
def get_tasks(user_id: int, order: str = 'asc'):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    if order == 'asc':
        cur.execute(
            'SELECT id, task_text FROM tasks WHERE user_id=? ORDER BY task_text ASC',
            (user_id,)
        )
    else:
        cur.execute(
            'SELECT id, task_text FROM tasks WHERE user_id=? ORDER BY task_text DESC',
            (user_id,)
        )
    rows = cur.fetchall()
    conn.close()
    return rows



def delete_task(task_id: int, user_id: int):
    """Удаляем задачу и обновляем статистику"""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('DELETE FROM tasks WHERE id=?', (task_id,))
    conn.commit()
    conn.close()
    increment_task_done(user_id)

def clear_tasks(user_id: int):
    """Удалить все задачи у пользователя"""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('DELETE FROM tasks WHERE user_id=?', (user_id,))
    conn.commit()
    conn.close()

#! ---------------------------------
#! Работа с пользователями 
#! ---------------------------------
def add_user(user_id: int, username: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor() 
    cur.execute(
        'INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)',
        (user_id, username)
    )
    conn.commit()
    conn.close()

# Обновляем статистику при добавлении задачи
def increment_task_total(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor() 
    cur.execute('UPDATE users SET tasks_total = tasks_total + 1 WHERE user_id=?',
                (user_id,)
    )
    conn.commit()
    conn.close()

# Обновляем статистику при выполнении задачи
def increment_task_done(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor() 
    cur.execute('UPDATE users SET tasks_done = tasks_done + 1 WHERE user_id=?', 
                (user_id,)
    )
    conn.commit()
    conn.close()


# Получение профиля пользователя 
def get_user_profile(user_id:int):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        'SELECT user_id, username, tasks_total, tasks_done FROM users WHERE user_id=?', 
        (user_id,)
    )
    user = cur.fetchone()
    conn.close()
    return user


#! ---------------------------
#! Достижения
#! ---------------------------

def check_achievements(user_id: int):
    user = get_user_profile(user_id)
    if not user:
        return []
    
    _, _, tasks_total, tasks_done = user
    achievements = []

    if tasks_done >= 1:
        achievements.append("🎯 Первая выполненная задача!")

    if tasks_done >= 10:
        achievements.append("💪 10 задач выполнено!")

    if tasks_done >= 50:
        achievements.append("🏆 Ты монстр продуктивности — 50 задач!")

    if tasks_total >= 100:
        achievements.append("🔥 Ты добавил 100 задач!")

    return achievements