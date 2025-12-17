import aiosqlite

DB_PATH = "tasks.db"

async def init_db(db):
    await db.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed BOOLEAN NOT NULL CHECK (completed IN (0,1))
        )
    """)
    await db.commit()


async def get_tasks(db, completed=None):
    if completed is None:
        cursor = await db.execute("SELECT * FROM tasks")
    else:
        val = 1 if completed else 0
        cursor = await db.execute("SELECT * FROM tasks WHERE completed=?", (val,))
    rows = await cursor.fetchall()
    return [{key: row[key] for key in row.keys()} for row in rows]


async def create_task(db, title):
    cursor = await db.execute(
        "INSERT INTO tasks (title, completed) VALUES (?, ?)",
        (title, 0)
    )
    await db.commit()
    task_id = cursor.lastrowid
    return {"id": task_id, "title": title, "completed": False}


async def complete_task(db, task_id):
    await db.execute("UPDATE tasks SET completed=1 WHERE id=?", (task_id,))
    await db.commit()
    cursor = await db.execute("SELECT * FROM tasks WHERE id=?", (task_id,))
    row = await cursor.fetchone()
    if row is None:
        return None
    return {key: row[key] for key in row.keys()}


async def delete_task(db, task_id):
    cursor = await db.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    await db.commit()
    return cursor.rowcount > 0