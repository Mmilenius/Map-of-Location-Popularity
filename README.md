# Map of Location Popularity

## Як запустити проєкт (Локально)

Переконайтеся, що у вас встановлені **Docker** та **Docker Compose**.

### 1. Клонування та запуск
Зклонуйте репозиторій та запустіть контейнери:
```bash
docker-compose up --build
```

### 2. Застосування міграцій бази даних
Відкрийте нове вікно терміналу і виконайте:
```bash
docker-compose exec web python manage.py makemigrations
docker-compose exec web python manage.py migrate
```

### 3. Створення суперкористувача (Адміністратора)
```bash
docker-compose exec web python manage.py createsuperuser
```

---

## Доступ до сервісів

Після успішного запуску, сервіси будуть доступні за такими адресами:
- **REST API:** `http://127.0.0.1:8000/api/`
- **Swagger UI (Документація):** `http://127.0.0.1:8000/api/docs/`
- **Django Admin:** `http://127.0.0.1:8000/admin/`
- **Mailhog (Тестування Email):** `http://127.0.0.1:8025/`

---

## Запуск автоматизованих тестів

Проєкт покритий авто-тестами (APITestCase). Для їх запуску виконайте:
```bash
docker-compose exec web python manage.py test
```
