import aiosqlite
import logging

DB_NAME = "requests.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                username TEXT,
                floor TEXT,
                location TEXT,
                description TEXT NOT NULL,
                photo_id TEXT,
                status TEXT DEFAULT 'Новая',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        await db.commit()
        logging.info("Database initialized.")

async def add_request(user_id, username, floor, location, description, photo_id):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute('''
            INSERT INTO requests (user_id, username, floor, location, description, photo_id, status)
            VALUES (?, ?, ?, ?, ?, ?, 'Новая')
        ''', (user_id, username, floor, location, description, photo_id))
        await db.commit()
        return cursor.lastrowid

async def get_request(request_id):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute('SELECT * FROM requests WHERE id = ?', (request_id,)) as cursor:
            return await cursor.fetchone()

async def update_request_status(request_id, status):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('UPDATE requests SET status = ? WHERE id = ?', (status, request_id))
        await db.commit()

async def get_active_requests_by_floor():
    # Returns a list of active requests ordered by floor
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM requests WHERE status NOT IN ('Выполнено', 'Отменено') ORDER BY floor") as cursor:
            return await cursor.fetchall()

async def get_user_last_request_time(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute('SELECT created_at FROM requests WHERE user_id = ? ORDER BY id DESC LIMIT 1', (user_id,)) as cursor:
            row = await cursor.fetchone()
            if row:
                return row[0]
            return None
