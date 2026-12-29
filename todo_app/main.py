from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
import sqlite3


DB_PATH = "tasks.db"

app = FastAPI(
    title="ToDo-service", 
    openapi_tags=[{"name": "tasks", "description": "Операции с задачами"}],
    version="1.0.0",
)


# ===== Pydantic-схемы =====

# схема входа
class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(default=None, max_length=1000)
    completed: bool = False

# схема выхода
class Task(TaskBase):
    id: int

# схема входа
class TaskUpdate(BaseModel):
    title: str = Field(default=None, min_length=1, max_length=200)
    description: str = Field(default=None, max_length=1000)
    completed: bool = None


# ===== Подключение к SQLite =====
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
conn.row_factory = sqlite3.Row

# ===== Создание таблицы, если её еще нет =====
conn.execute(
    """
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        completed INTEGER NOT NULL DEFAULT 0
    )
    """
)
conn.commit()


# ===== Эндпоинты =====

# POST /tasks
@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def create_task(payload: TaskBase):
    cur = conn.execute(
        "INSERT INTO tasks (title, description, completed) VALUES (?, ?, ?)",
        (payload.title, payload.description, int(payload.completed)),
    )
    conn.commit()
    task_id = cur.lastrowid
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return Task(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"]),
    )

# GET /tasks
@app.get("/tasks", response_model=list[Task], status_code=status.HTTP_200_OK, tags=["tasks"])
def list_tasks():
    rows = conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    return [
        Task(
            id=r["id"],
            title=r["title"],
            description=r["description"],
            completed=bool(r["completed"]),
        )
        for r in rows
    ]

# GET /tasks/{task_id}
@app.get("/tasks/{task_id}", response_model=Task, status_code=status.HTTP_200_OK, tags=["tasks"])
def get_task(task_id: int):
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return Task(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"]),
    )

# PUT /tasks/{task_id}
@app.put("/tasks/{task_id}", response_model=Task, status_code=status.HTTP_200_OK, tags=["tasks"])
def update_task(task_id: int, payload: TaskUpdate):
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")

    new_title = payload.title if payload.title is not None else row["title"]
    new_description = (
        payload.description
        if payload.description is not None
        else row["description"]
    )
    new_completed = (
        payload.completed
        if payload.completed is not None
        else bool(row["completed"])
    )

    conn.execute(
        "UPDATE tasks SET title = ?, description = ?, completed = ? WHERE id = ?",
        (new_title, new_description, int(new_completed), task_id),
    )
    conn.commit()
    updated = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return Task(
        id=updated["id"],
        title=updated["title"],
        description=updated["description"],
        completed=bool(updated["completed"]),
    )

# DELETE /tasks/{task_id}
@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["tasks"])
def delete_task(task_id: int):
    cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")