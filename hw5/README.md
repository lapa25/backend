# HW6

## Описание

В рамках домашней работы реализованы:

* CRUD API для моделей `Post` и `Comment`
* data migration с тестовыми данными
* кастомные endpoints:

  * `GET /api/posts/{id}/stats/` — агрегированная статистика по посту
  * `GET /api/posts/popular/` — список популярных постов с короткими данными
* Swagger-документация API
* Dockerfile для backend
* `docker-compose.yml` для запуска backend и PostgreSQL

---

## Структура проекта

* `back/` — Django backend
* `storage/` — файлы из предыдущего дз
* `docker-compose.yml` — основной запуск проекта для HW6

---

## Запуск проекта локально

### 1. Поднять postgresql - из корня проекта

```bash
docker compose up db -d
```

### 2. Перейти в папку backend

```bash
cd back
```

### 3. Создать виртуальное окружение

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Установить зависимости

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 5. Применить миграции

```bash
python manage.py migrate
```

### 6. Запустить сервер

```bash
python manage.py runserver
```

После запуска приложение будет доступно по адресу:

`http://127.0.0.1:8000/`

---

## Запуск через Docker

Из корня проекта выполнить:

```bash
docker compose up --build
```

После запуска приложение будет доступно по адресам:

* backend: `http://127.0.0.1:8000/`
* swagger: `http://127.0.0.1:8000/api/docs/`

---

## Применение миграций

### Локально

```bash
cd back
python manage.py migrate
```

### В Docker

```bash
docker compose exec app python manage.py migrate
```

---

## Создание суперпользователя

### Локально

```bash
cd back
python manage.py createsuperuser
```

### В Docker

```bash
docker compose exec app python manage.py createsuperuser
```

---

## Swagger / API docs

Документация доступна по адресам:

* Schema: `http://127.0.0.1:8000/api/schema/`
* Swagger UI: `http://127.0.0.1:8000/api/docs/`

---

## Реализованные endpoints

### Posts

* `GET /api/posts/`
* `POST /api/posts/`
* `GET /api/posts/{id}/`
* `PUT /api/posts/{id}/`
* `PATCH /api/posts/{id}/`
* `DELETE /api/posts/{id}/`

### Comments

* `GET /api/comments/`
* `POST /api/comments/`
* `GET /api/comments/{id}/`
* `PUT /api/comments/{id}/`
* `PATCH /api/comments/{id}/`
* `DELETE /api/comments/{id}/`

### Custom endpoints

* `GET /api/posts/{id}/stats/`
* `GET /api/posts/popular/`

---

## Мок-данные

В проекте добавлена data migration, которая создаёт тестовые данные:

* пользователей
* посты
* комментарии
* лайки

Эти данные применяются вместе с миграциями командой:

```bash
python manage.py migrate
```

---

made by Антонина Лапа
