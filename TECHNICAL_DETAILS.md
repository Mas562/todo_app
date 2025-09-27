# 🔧 Технические детали Smart To-Do List

## 🏗️ Архитектура приложения

### Основные компоненты

```
┌─────────────────────────────────────────────────────────────┐
│                    Smart To-Do List                        │
├─────────────────────────────────────────────────────────────┤
│  GUI Layer (Tkinter)                                       │
│  ├── TodoApp (main.py)                                     │
│  ├── Theme System (DARK_THEME, LIGHT_THEME)               │
│  └── UI Components (Buttons, Labels, Frames)              │
├─────────────────────────────────────────────────────────────┤
│  Business Logic Layer                                      │
│  ├── Task Management                                       │
│  ├── Pomodoro Timer                                        │
│  ├── AI Chat System                                        │
│  └── Motivation System                                     │
├─────────────────────────────────────────────────────────────┤
│  Data Layer                                                │
│  ├── Database (SQLite)                                     │
│  ├── Task Storage                                          │
│  ├── User Profile                                          │
│  └── Statistics                                            │
├─────────────────────────────────────────────────────────────┤
│  External Services                                         │
│  ├── Hugging Face API                                      │
│  ├── AI Models (DeepSeek, DialoGPT, etc.)                 │
│  └── Fallback System                                       │
└─────────────────────────────────────────────────────────────┘
```

## 📊 База данных

### Схема таблиц

#### tasks
```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    color TEXT DEFAULT '#4A90E2',
    deadline DATE,
    priority INTEGER DEFAULT 2,
    completed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### pomodoro_sessions
```sql
CREATE TABLE pomodoro_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER,
    session_date DATE,
    duration INTEGER,
    FOREIGN KEY (task_id) REFERENCES tasks (id)
);
```

#### moods
```sql
CREATE TABLE moods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mood_type TEXT NOT NULL,
    date DATE UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### user_profile
```sql
CREATE TABLE user_profile (
    id INTEGER PRIMARY KEY,
    level TEXT DEFAULT 'Новичок',
    total_points INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🤖 ИИ-система

### Архитектура ИИ

```
┌─────────────────────────────────────────────────────────────┐
│                    AI Chat System                          │
├─────────────────────────────────────────────────────────────┤
│  Primary: DeepSeek-V3-0324-fast                           │
│  ├── Router API: router.huggingface.co/nebius/v1/chat/    │
│  ├── Context Management (chat_history)                    │
│  └── System Prompt (Productivity Coach)                   │
├─────────────────────────────────────────────────────────────┤
│  Fallback 1: DialoGPT-medium                              │
│  ├── Direct API: huggingface.co/api/models/               │
│  ├── Simple Prompt Format                                 │
│  └── Context-free Responses                               │
├─────────────────────────────────────────────────────────────┤
│  Fallback 2: Local Responses                              │
│  ├── Keyword-based Matching                               │
│  ├── Predefined Responses                                 │
│  └── Always Available                                     │
└─────────────────────────────────────────────────────────────┘
```

### Промпты и контекст

#### Системный промпт
```
Ты - ИИ-коуч по продуктивности и планированию задач. 
Помогай пользователю с:
- Планированием и приоритизацией задач
- Мотивацией и советами по продуктивности
- Техниками тайм-менеджмента (Pomodoro, GTD)
- Решением проблем с концентрацией
- Созданием здоровых рабочих привычек

Отвечай дружелюбно, используй эмодзи, давай конкретные советы.
```

#### Контекст диалога
- Сохраняется последние 10 сообщений
- Включает роли: system, user, assistant
- Автоматически обрезается при превышении лимита

## 🎨 Система тем

### Структура Theme

```python
class Theme:
    def __init__(self, name, primary_bg, task_bg, border_color, 
                 accent_color, text_color, completed_color, 
                 chat_bg, success_color, warning_color, error_color):
        # Все цвета темы
```

### Тёмная тема
```python
DARK_THEME = Theme(
    "Тёмная",
    "#0f0f23",  # Основной фон
    "#1a1a2e",  # Карточки задач
    "#16213e",  # Границы
    "#00d4ff",  # Акцентный цвет
    "#e0e6ed",  # Текст
    "#6c757d",  # Выполненные задачи
    "#16213e",  # Фон чата
    "#00ff88",  # Успех
    "#ffaa00",  # Предупреждение
    "#ff4757"   # Ошибка
)
```

### Светлая тема
```python
LIGHT_THEME = Theme(
    "Светлая",
    "#f8f9fa",  # Основной фон
    "#ffffff",  # Карточки задач
    "#e9ecef",  # Границы
    "#007bff",  # Акцентный цвет
    "#212529",  # Текст
    "#6c757d",  # Выполненные задачи
    "#f1f3f4",  # Фон чата
    "#28a745",  # Успех
    "#ffc107",  # Предупреждение
    "#dc3545"   # Ошибка
)
```

## 🍅 Pomodoro Timer

### Алгоритм работы

```python
def pomodoro_cycle():
    # 25 минут работы
    work_time = 25 * 60  # секунды
    
    # 5 минут перерыва (короткий)
    short_break = 5 * 60
    
    # 15-30 минут перерыва (длинный после 4 циклов)
    long_break = 15 * 60
    
    # Цикл: работа -> короткий перерыв -> работа -> ...
    # После 4 циклов: длинный перерыв
```

### Отслеживание сессий
- Каждая сессия сохраняется в БД
- Связь с конкретной задачей
- Статистика по дням/неделям
- Визуальный прогресс-бар

## 📊 Система мотивации

### Уровни пользователя

```python
LEVELS = {
    "Новичок": 0,
    "Ученик": 100,
    "Специалист": 300,
    "Эксперт": 500,
    "Мастер": 1000
}
```

### Очки за действия
- Создание задачи: +1 очко
- Выполнение задачи: +5 очков
- Pomodoro сессия: +2 очка
- Еженедельная активность: +10 очков

### Мотивационные сообщения
- Анализ количества активных задач
- Учёт настроения пользователя
- Персонализированные советы
- Празднование достижений

## 🎨 Цветные смайлики

### Система тегов

```python
def add_colored_text(self, text):
    # Словарь смайликов и цветов
    emoji_colors = {
        '😊': '#ffd93d',  # Жёлтые (радость)
        '😍': '#ff6b6b',  # Розовые (любовь)
        '🤗': '#a8e6cf',  # Зелёные (размышления)
        '😡': '#ff6b6b',  # Красные (злость)
        # ... более 100 смайликов
    }
    
    # Применение цветов через Tkinter tags
    for emoji, color in emoji_colors.items():
        if emoji in text:
            self.chat_output.tag_config(f"emoji_{i}", foreground=color)
```

## 🔄 Обработка ошибок

### Иерархия fallback

1. **DeepSeek API** (основной)
   - Ошибка 503 → попробовать другую модель
   - Ошибка 429 → подождать и повторить
   - Таймаут → перейти к fallback

2. **DialoGPT API** (резервный)
   - Простой формат запроса
   - Меньше контекста
   - Более стабильный

3. **Локальные ответы** (всегда работает)
   - Ключевые слова в запросе
   - Предопределённые ответы
   - Гарантированная доступность

### Логирование
```python
print(f"🔄 Пробуем {model}...")
print(f"📊 Статус {model}: {response.status_code}")
print(f"✅ Успех с {model}: '{text}'")
print(f"❌ Ошибка {model}: {response.status_code}")
```

## 🚀 Производительность

### Оптимизации
- Ленивая загрузка задач
- Кэширование мотивационных сообщений
- Асинхронные ИИ-запросы
- Минимальные обновления UI

### Память
- Очистка истории чата (последние 10 сообщений)
- Удаление старых задач (опционально)
- Компактное хранение в SQLite

## 🔒 Безопасность

### Токены и секреты
- Отдельный файл `secrets.py`
- Не коммитится в Git
- Локальное хранение

### Данные пользователя
- Локальная SQLite база
- Шифрование не требуется (персональное использование)
- Резервное копирование через экспорт

## 🧪 Тестирование

### Рекомендуемые тесты
```python
def test_task_creation():
    # Тест создания задачи
    
def test_theme_switching():
    # Тест переключения тем
    
def test_ai_fallback():
    # Тест системы fallback
    
def test_pomodoro_timer():
    # Тест Pomodoro таймера
```

### Тестовые данные
- Фиктивные задачи
- Мок ИИ-ответов
- Тестовые темы
- Симуляция ошибок API

---

**Техническая документация обновляется с каждой версией приложения!** 🔧✨
