# SoundPulse

Веб-сервис анализа музыкальных релизов и отслеживания популярности исполнителей
на **SoundCloud**. Сервис собирает характеристики релизов (прослушивания, лайки,
репосты) и замеры подписчиков по датам, строит динамику популярности
исполнителей и помогает находить артистов под нужный критерий: самые
популярные, с высокой вовлечённостью аудитории или набирающие популярность.

**Ссылка на рабочий проект:** https://ВАШ-ЛОГИН.pythonanywhere.com

## Возможности

- Каталог исполнителей и релизов с фильтрами, поиском и сортировкой.
- График динамики популярности исполнителя (рост подписчиков по датам).
- Раздел аналитики: прослушивания и вовлечённость по жанрам, топ исполнителей
  (Pandas + Matplotlib).
- Подбор исполнителей по жанру и приоритету (популярность / вовлечённость / рост).
- Личный список отслеживаемых исполнителей.
- Отзывы на релизы с оценкой.
- Загрузка релизов из SoundCloud API (опционально).

## Технологии

- **Python 3.12**, **Django 5.0**
- **Pandas** — агрегация метрик
- **Matplotlib** — построение графиков
- **requests** — интеграция с SoundCloud API
- **python-dotenv** — конфигурация через `.env`
- **WhiteNoise** — отдача статики на проде
- **Bootstrap 5** — адаптивный интерфейс
- **SQLite** — база данных

## Скриншоты

![Главная страница](docs/screenshot_home.png)
*Главная страница с топом исполнителей*

![Динамика популярности](docs/screenshot_artist.png)
*Страница исполнителя с графиком динамики популярности*

![Аналитика](docs/screenshot_analytics.png)
*Сводная аналитика по жанрам и исполнителям*

## Как запустить проект локально

1. **Клонируйте репозиторий:**
   ```bash
   git clone https://github.com/ВАШ-ЛОГИН/soundpulse.git
   cd soundpulse
   ```
2. **Создайте и активируйте виртуальное окружение:**
   ```bash
   python -m venv venv
   source venv/bin/activate      # Linux/Mac
   venv\Scripts\activate         # Windows
   ```
3. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Создайте файл `.env`** (по образцу `.env.example`):
   ```
   SECRET_KEY=ваш-секретный-ключ
   DEBUG=True
   ALLOWED_HOSTS=127.0.0.1,localhost
   SOUNDCLOUD_CLIENT_ID=
   ```
5. **Выполните миграции и наполните базу:**
   ```bash
   python manage.py migrate
   python manage.py seed_demo
   ```
6. **Создайте администратора и запустите сервер:**
   ```bash
   python manage.py createsuperuser
   python manage.py runserver
   ```
   Откройте http://127.0.0.1:8000/

## Структура проекта

```
soundpulse/
├── config/                 # настройки проекта
├── music/
│   ├── models.py           # 6 связанных моделей
│   ├── views.py            # представления
│   ├── forms.py            # формы с валидацией
│   ├── admin.py            # настройка админки
│   ├── discovery.py        # алгоритм подбора исполнителей
│   ├── analytics.py        # Pandas + Matplotlib
│   ├── management/commands/
│   │   ├── seed_demo.py         # наполнение демо-данными
│   │   └── fetch_soundcloud.py  # загрузка из SoundCloud API
│   ├── templatetags/
│   └── templates/
├── requirements.txt
├── .gitignore
├── .env.example
└── TZ.md
```

## О SoundCloud API

Команда `fetch_soundcloud` обращается к публичному API SoundCloud по `client_id`.
Обратите внимание: на текущий момент регистрация приложения в SoundCloud
требует подписки **Artist Pro**, поэтому основная аналитика проекта построена на
библиотеках анализа данных и работает без ключа. Если ключ есть, добавьте его в
`SOUNDCLOUD_CLIENT_ID` в `.env` и выполните:

```bash
python manage.py fetch_soundcloud "lo-fi" --genre lo-fi --limit 20
```

> Проект учебный и не связан с SoundCloud.
