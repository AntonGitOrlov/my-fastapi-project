# FastAPI Projects: ToDo-сервис и Сервис сокращения URL (Short URL)

Данный проект - два независимых микросервиса на базе FastAPI с хранением данных в SQLite:
- **ToDo-сервис** (`todo_app/`) - CRUD-операции для списка задач.
- **Сервис сокращения URL (Short URL)**(`shorturl_app/`) - создание коротких ссылок для длинных URL, перенаправление по короткому идентификатору и предоставление информацию о ссылке.
## Структура проекта

```
.
├── todo_app/          # ToDo-сервис: main.py, requirements.txt, Dockerfile
├── shorturl_app/      # Short URL: main.py, requirements.txt, Dockerfile
└── README.md
```
## Эндпоинты проекта

| Сервис    | Метод и путь              | Описание                                                                |
| --------- | ------------------------- | ----------------------------------------------------------------------- |
| ToDo      | `POST /tasks`             | создание задачи (`title`, `description?`, `completed=false`)            |
| ToDo      | `GET /tasks`              | получение списка всех задач                                             |
| ToDo      | `GET /tasks/{task_id}`    | получение задачи по ID                                                  |
| ToDo      | `PUT /tasks/{task_id}`    | обновление задачи по ID                                                 |
| ToDo      | `DELETE /tasks/{task_id}` | удаление задачи                                                         |
| Short URL | `POST /shorten`           | принимает полный URL (JSON: `{“url”:"…"}`) и возвращает короткую ссылку |
| Short URL | `GET /{short_id}`         | перенаправляет на полный URL, если он существует                        |
| Short URL | `GET /stats/{short_id}`   | возвращает файл JSON с информацией о полном URL                         |

## Локальный запуск
**ToDo-сервис:**
```bash
pip install -r todo_app/requirements.txt
python -m uvicorn todo_app.main:app --reload --port 8000
```
Документация: `http://localhost:8000/docs`

**Сервис сокращения URL (Short URL):**
```bash
pip install -r shorturl_app/requirements.txt
python -m uvicorn shorturl_app.main:app --reload --port 8001
```
Документация: `http://localhost:8001/docs`
## Запуск через Docker

```bash
# создание (явное) именованных томов (если ещё не созданы)
docker volume create todo_data
docker volume create shorturl_data

# проверка создания томов
docker volume ls

# сборка образов (если ещё не собраны)
docker build -t todo-image ./todo_app/
docker build -t shorturl-image ./shorturl_app/

# проверка создания образов
docker images

# запуск контейнеров
docker run -d -p 8000:80 -v todo_data:/app/data todo-image
docker run -d -p 8001:80 -v shorturl_data:/app/data shorturl-image

# проверка запуска контейнеров
docker ps
```
## Проверка (через терминал)
**ToDo-сервис:**
```bash
# создание задачи
curl -X POST http://localhost:8000/tasks \
	-H "Content-Type: application/json" \
	-d '{"title": "Задача 1", "description": "Проверка сохранения данных в томе"}'

# вывод списка задач
curl http://localhost:8000/tasks

# перезапуск контейнера
docker restart <имя_или_ID_контейнера>

# проверка сохранения списка задач
curl http://localhost:8000/tasks          # ок, если задача сохранилась
```

**Сервис сокращения URL (Short URL):**
```bash
# создание сокращенного URL
curl -X POST http://localhost:8001/shorten \
	-H "Content-Type: application/json" \
	-d '{"url": "https://www.w3schools.com/"}'

# вывод данных о ссылке
curl http://localhost:8001/stats/<ID>

# перезапуск контейнера
docker restart <имя_или_ID_контейнера>

# проверка сохранения данных о ссылке
curl http://localhost:8001/stats/<ID>     # ок, если данные по ссылке такие же
```
## Публикация образов и их запуск через Docker Hub
```bash
# локальная сборка образов
docker build -t antondockorlov/todo-service:latest todo_app/
docker build -t antondockorlov/shorturl-service:latest shorturl_app/

# вход в Docker Hub и пуши образов
docker login
docker push antondockorlov/todo-service:latest
docker push antondockorlov/shorturl-service:latest

# запуск контейнеров
docker run -d -p 8000:80 -v todo_data:/app/data antondockorlov/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data antondockorlov/shorturl-service:latest
```
## Загрузка на GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin git@github.com:AntonGitOrlov/my-fastapi-project.git
git push -u origin main
```
## Ссылки для отчёта
- **GitHub:** `https://github.com/AntonGitOrlov/my-fastapi-project`
- **Docker Hub:**
	- **ToDo-сервис:** `https://hub.docker.com/r/antondockorlov/todo-service`
	- **Сервис сокращения URL (Short URL):** `https://hub.docker.com/r/antondockorlov/shorturl-service`