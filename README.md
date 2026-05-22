# FastAPI Control Work #5

## Локальный запуск

```bash
# Создание виртуального окружения
python -m venv .venv

# Активация (Windows)
.venv\Scripts\activate
# Активация (Linux/Mac)
source .venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt

# Запуск приложения
uvicorn app.main:app --reload
Запуск тестов
bash
pytest -v
Запуск через Docker
bash
# Сборка и запуск
docker compose up --build

# Проверка работы
curl http://localhost:8000/tasks -H "X-User-Id: 10"
API Endpoints
Задачи (Tasks)

POST /tasks - Создание задачи

GET /tasks - Получение списка задач

GET /tasks/{task_id} - Получение задачи по ID

PATCH /tasks/{task_id}/status - Изменение статуса

DELETE /tasks/{task_id} - Удаление задачи

Пользователи (Users)
GET /users/me - Информация о текущем пользователе

GET /users/{user_id} - Информация о пользователе (admin)

Администрирование (Admin)
GET /admin/stats - Статистика по задачам

DELETE /admin/tasks/{task_id} - Удаление любой задачи

WebSocket
ws://localhost:8000/ws/rooms/{room_id}?username={username} - Чат

Health
GET /health - Проверка состояния