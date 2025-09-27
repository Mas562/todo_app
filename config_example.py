# 📋 Пример конфигурации Smart To-Do List

# Скопируйте этот файл в config.py и настройте под свои нужды

# === НАСТРОЙКИ ИИ ===
# Токен Hugging Face для ИИ-чата
# Получите на https://huggingface.co/settings/tokens
HF_TOKEN = "hf_your_token_here"

# Модель ИИ по умолчанию
DEFAULT_AI_MODEL = "deepseek-ai/DeepSeek-V3-0324-fast"

# Таймаут запросов к ИИ (в секундах)
AI_TIMEOUT = 30

# Максимальная длина контекста диалога
MAX_CHAT_HISTORY = 10

# === НАСТРОЙКИ POMODORO ===
# Длительность рабочей сессии (в минутах)
POMODORO_WORK_TIME = 25

# Длительность короткого перерыва (в минутах)
POMODORO_SHORT_BREAK = 5

# Длительность длинного перерыва (в минутах)
POMODORO_LONG_BREAK = 15

# Количество сессий до длинного перерыва
POMODORO_SESSIONS_BEFORE_LONG_BREAK = 4

# === НАСТРОЙКИ СИСТЕМЫ ОЧКОВ ===
# Очки за создание задачи
POINTS_FOR_TASK_CREATION = 1

# Очки за выполнение задачи
POINTS_FOR_TASK_COMPLETION = 5

# Очки за Pomodoro сессию
POINTS_FOR_POMODORO_SESSION = 2

# Очки за еженедельную активность
POINTS_FOR_WEEKLY_ACTIVITY = 10

# Уровни пользователя (очки)
USER_LEVELS = {
    "Новичок": 0,
    "Ученик": 100,
    "Специалист": 300,
    "Эксперт": 500,
    "Мастер": 1000,
    "Легенда": 2000
}

# === НАСТРОЙКИ ИНТЕРФЕЙСА ===
# Размер окна по умолчанию
DEFAULT_WINDOW_SIZE = "900x700"

# Минимальный размер окна
MIN_WINDOW_SIZE = "600x400"

# Тема по умолчанию ("dark" или "light")
DEFAULT_THEME = "dark"

# Шрифт по умолчанию
DEFAULT_FONT_FAMILY = "Segoe UI"

# Размеры шрифтов
FONT_SIZES = {
    "title": 18,
    "task": 13,
    "small": 11,
    "chat": 12,
    "button": 11
}

# === НАСТРОЙКИ БАЗЫ ДАННЫХ ===
# Имя файла базы данных
DATABASE_NAME = "tasks.db"

# Автоматическое резервное копирование (в днях)
BACKUP_INTERVAL_DAYS = 7

# Максимальное количество резервных копий
MAX_BACKUP_FILES = 5

# === НАСТРОЙКИ УВЕДОМЛЕНИЙ ===
# Показывать уведомления о просроченных задачах
SHOW_OVERDUE_NOTIFICATIONS = True

# Показывать уведомления о дедлайнах
SHOW_DEADLINE_NOTIFICATIONS = True

# Время напоминания о дедлайне (в часах)
DEADLINE_REMINDER_HOURS = 24

# === НАСТРОЙКИ ЭКСПОРТА ===
# Форматы экспорта
EXPORT_FORMATS = ["csv", "json", "txt"]

# Включить экспорт в экспорт
INCLUDE_COMPLETED_TASKS_IN_EXPORT = True

# Включить статистику в экспорт
INCLUDE_STATISTICS_IN_EXPORT = True

# === НАСТРОЙКИ ЛОГИРОВАНИЯ ===
# Уровень логирования ("DEBUG", "INFO", "WARNING", "ERROR")
LOG_LEVEL = "INFO"

# Включить логирование в файл
LOG_TO_FILE = True

# Имя файла лога
LOG_FILE_NAME = "todo_app.log"

# Максимальный размер файла лога (в МБ)
MAX_LOG_FILE_SIZE_MB = 10

# === НАСТРОЙКИ ПРОИЗВОДИТЕЛЬНОСТИ ===
# Автосохранение изменений (в секундах)
AUTO_SAVE_INTERVAL = 30

# Максимальное количество задач для отображения
MAX_TASKS_DISPLAY = 1000

# Включить кэширование
ENABLE_CACHING = True

# Размер кэша (в МБ)
CACHE_SIZE_MB = 50

# === НАСТРОЙКИ БЕЗОПАСНОСТИ ===
# Шифровать базу данных
ENCRYPT_DATABASE = False

# Пароль для базы данных (если включено шифрование)
DATABASE_PASSWORD = ""

# Автоматическая блокировка (в минутах неактивности)
AUTO_LOCK_MINUTES = 30

# === НАСТРОЙКИ ИНТЕГРАЦИИ ===
# Включить интеграцию с календарём
ENABLE_CALENDAR_INTEGRATION = False

# Включить интеграцию с почтой
ENABLE_EMAIL_INTEGRATION = False

# Включить интеграцию с облачными сервисами
ENABLE_CLOUD_SYNC = False

# === НАСТРОЙКИ ДОСТУПНОСТИ ===
# Включить поддержку скрин-ридеров
ENABLE_SCREEN_READER_SUPPORT = False

# Высокий контраст
HIGH_CONTRAST_MODE = False

# Увеличенные шрифты
LARGE_FONTS = False

# === НАСТРОЙКИ РАЗРАБОТКИ ===
# Режим отладки
DEBUG_MODE = False

# Показывать отладочную информацию
SHOW_DEBUG_INFO = False

# Включить профилирование
ENABLE_PROFILING = False

# === ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ ===

# Пример 1: Настройка для работы
WORK_CONFIG = {
    "DEFAULT_THEME": "light",
    "POMODORO_WORK_TIME": 25,
    "SHOW_DEADLINE_NOTIFICATIONS": True,
    "AUTO_SAVE_INTERVAL": 60
}

# Пример 2: Настройка для личного использования
PERSONAL_CONFIG = {
    "DEFAULT_THEME": "dark",
    "POMODORO_WORK_TIME": 30,
    "SHOW_OVERDUE_NOTIFICATIONS": True,
    "ENABLE_CACHING": True
}

# Пример 3: Настройка для разработки
DEV_CONFIG = {
    "DEBUG_MODE": True,
    "SHOW_DEBUG_INFO": True,
    "LOG_LEVEL": "DEBUG",
    "ENABLE_PROFILING": True
}

# === ВАЛИДАЦИЯ КОНФИГУРАЦИИ ===

def validate_config():
    """Проверяет корректность конфигурации."""
    errors = []
    
    # Проверка токена ИИ
    if not HF_TOKEN or HF_TOKEN == "hf_your_token_here":
        errors.append("HF_TOKEN не настроен")
    
    # Проверка размеров окна
    try:
        width, height = map(int, DEFAULT_WINDOW_SIZE.split('x'))
        if width < 400 or height < 300:
            errors.append("Размер окна слишком мал")
    except ValueError:
        errors.append("Неверный формат размера окна")
    
    # Проверка уровней пользователя
    if not isinstance(USER_LEVELS, dict) or not USER_LEVELS:
        errors.append("USER_LEVELS должен быть непустым словарём")
    
    return errors

# === ПРИМЕНЕНИЕ КОНФИГУРАЦИИ ===

def apply_config():
    """Применяет настройки конфигурации."""
    # Здесь можно добавить код для применения настроек
    pass

if __name__ == "__main__":
    # Проверка конфигурации при запуске
    errors = validate_config()
    if errors:
        print("Ошибки в конфигурации:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("Конфигурация корректна!")
