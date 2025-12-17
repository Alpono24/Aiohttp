#___________________________________________________________Start #1
from email.policy import default
# import asyncio
# import time
# from aiohttp import web
#
# async def handle(request):
#     print(f"[{time.strftime('%X')}] Start")
#     await asyncio.sleep(3)
#     print(f"[{time.strftime('%X')}] Finish")
#     return web.Response(text = "Ho Ho Ho!!!")
#
# app_t = web.Application()
#
# app_t.add_routes(
#     [
#         web.get('/', handle)
#     ]
# )
#
# web.run_app(app_t, host="localhost", port=8090)
#___________________________________________________________End #1

#___________________________________________________________Start #2
# from aiohttp import web
"""
Этот модуль предназначен для создания асинхронных веб-серверов 
и клиентских приложений на Python. Вот что именно происходит:
- `aiohttp`: 
Это библиотека для асинхронного программирования на Python, 
специально разработанная для реализации высокопроизводительных сетевых приложений.
- `web`:
Подмодуль внутри aiohttp, обеспечивающий функциональность для построения HTTP-сервисов и серверов. 
Он позволяет создавать маршруты (routes), обрабатывать запросы и отвечать на них, 
поддерживать сеансы пользователей и многое другое.
Таким образом, импорт модуля web подготовит среду разработки для дальнейшего 
написания асинхронного веб-приложения на Python.
"""
#
# tasks_t = []
# count = 1
#
# taska_t = {
#     "id": count,
#     "title":"",
#     "completed": True,
# }
#
# async def list_tasks_t(request):
#     completed_filter = request.query.get('completed')
#     if completed_filter:
#         filtered = [t for t in tasks_t if t['completed'] == (completed_filter.lower() == 'true')]
#     else:
#         filtered = tasks_t
#     return web.json_response(filtered)
#
# async def create_task_t(request):
#     global count
#     data = await request.json()
#     task_t = {
#         'id': count,
#         'title': data.get('title', 'Без названия'),
#         'completed': False
#     }
#     tasks_t.append(task_t)
#     count +=1
#     return web.json_response(task_t)
#
# async def complete_task_t(request):
#     task_id = int(request.match_info['id'])
#     for task_t in tasks_t:
#         if task_t['id'] == task_id:
#             task_t['completed'] = True
#             return web.json_response(task_t)
#     return web.json_response({"error" : "Task not found"}, status = 404)
#
# async def delete_task_t(request):
#     task_id = int(request.match_info['id'])
#     for i, task in enumerate(tasks_t):
#         if task["id"] == task_id:
#             del tasks_t[i]
#             return web.json_response({"status": "deleted"})
#     return web.json_response({"error": "Task not found"}, status=404)
#
#
# app_t = web.Application()
"""
Строка создает экземпляр класса Application из библиотеки aiohttp.web. 
Объект приложения является основой любого веб-приложения, построенного на этой библиотеке. 
Он управляет всеми компонентами вашего сервера, такими как обработчики маршрутов, 
промежуточные слои обработки запросов (middleware), настройки и т.п.
"""
# app_t.add_routes(
#     [
#         web.get('/tasks', list_tasks_t),
#         web.post('/tasks', create_task_t),
#         web.put('/tasks/{id}/complete', complete_task_t),
#         web.delete('/tasks/{id}', delete_task_t),
#
#     ]
# )
"""
Метод add_routes() добавляет список маршрутов (URL-паттернов) в приложение. 
Каждый элемент списка представляет собой пару: метод HTTP-запроса и соответствующий обработчик. 
Эти маршруты позволяют вашему приложению реагировать на разные типы HTTP-запросов 
и отправлять соответствующие ответы клиентам.
"""
# web.run_app(app_t, host="localhost", port=8090)
"""
Код запускает ваше асинхронное веб-приложение, созданное ранее, 
используя библиотеку aiohttp. 

Запускает веб-сервер, который принимает входящие HTTP-запросы на указанный хост и порт.
- Регистрирует обработчики маршрутов, заданные вами ранее методом add_routes().
- Запускает цикл событий asyncio, позволяющий обрабатывать запросы асинхронно и эффективно.

После запуска этого кода ваш веб-сервер начнёт принимать 
обрабатывать запросы клиентов, перенаправляя их на зарегистрированные обработчики.
"""
#___________________________________________________________End #2




#___________________________________________________________Start #3

import asyncio
import time
import db
import aiosqlite

from aiohttp import web

tasks = []
next_id = 1


async def list_tasks(request):
    completed_filter = request.query.get('completed')
    if completed_filter:
        completed = completed_filter.lower() == "true"
    else:
        completed = False

    tasks = await db.get_tasks(request.app['db'], completed)
    return web.json_response(tasks)


async def create_task(request):
    data = await request.json()
    title = data.get("title", "Без названия")
    task = await db.create_task(request.app['db'], title)
    return web.json_response(task)


async def complete_task(request):
    task_id = int(request.match_info['id'])
    task = await db.complete_task(request.app['db'], task_id)
    if task:
        return web.json_response(task)
    return web.json_response({"error": "Task not found"}, status=404)


async def delete_task(request):
    task_id = int(request.match_info['id'])
    success = await db.delete_task(request.app['db'], task_id)
    if success:
        return web.json_response({"status": "deleted"})
    return web.json_response({"error": "Task not found"}, status=404)



async def create_app():
    app = web.Application()

    app['db'] = await aiosqlite.connect(db.DB_PATH)
    app['db'].row_factory = aiosqlite.Row

    await db.init_db(app['db'])

    app.add_routes(
        [
            web.get('/tasks', list_tasks),
            web.post('/tasks', create_task),
            web.put('/tasks/{id}/complete', complete_task),
            web.delete('/tasks/{id}', delete_task),
        ]
    )

    # Закрытие соединения при завершении
    async def on_cleanup(app):
        await app['db'].close()

    app.on_cleanup.append(on_cleanup)

    return app

if __name__ == '__main__':
    web.run_app(create_app(), host='localhost', port=8090)
#___________________________________________________________End #3