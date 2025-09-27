# 🧪 Тестирование Smart To-Do List

Этот каталог содержит тесты для приложения Smart To-Do List.

## 📁 Структура тестов

```
tests/
├── README.md           # Этот файл
├── test_tasks.py       # Основные тесты приложения
├── test_ui.py          # Тесты пользовательского интерфейса
├── test_database.py    # Тесты базы данных
├── test_ai.py          # Тесты ИИ-системы
└── fixtures/           # Тестовые данные
    ├── test_tasks.json
    └── test_database.db
```

## 🚀 Запуск тестов

### Все тесты
```bash
# Из корневой папки проекта
python -m pytest tests/

# Или с подробным выводом
python -m pytest tests/ -v

# Или с покрытием кода
python -m pytest tests/ --cov=main --cov-report=html
```

### Конкретные тесты
```bash
# Тесты базы данных
python -m pytest tests/test_database.py

# Тесты интерфейса
python -m pytest tests/test_ui.py

# Тесты ИИ
python -m pytest tests/test_ai.py
```

### Отдельные тест-кейсы
```bash
# Конкретный тест
python -m pytest tests/test_tasks.py::TestDatabase::test_add_task

# Тесты с определённым паттерном
python -m pytest tests/ -k "test_theme"
```

## 📋 Типы тестов

### 1. Unit тесты
Тестируют отдельные функции и методы:

```python
def test_add_task(self):
    """Тест добавления задачи"""
    task_id = self.db.add_task("Тест", "", "#FF0000", None, 2)
    self.assertIsNotNone(task_id)
```

### 2. Integration тесты
Тестируют взаимодействие компонентов:

```python
def test_task_creation_flow(self):
    """Тест полного цикла создания задачи"""
    # Создаём задачу через UI
    # Проверяем, что она появилась в БД
    # Проверяем, что она отображается в интерфейсе
```

### 3. UI тесты
Тестируют пользовательский интерфейс:

```python
def test_theme_switching(self):
    """Тест переключения тем"""
    app.toggle_theme()
    self.assertEqual(app.current_theme, LIGHT_THEME)
```

### 4. API тесты
Тестируют внешние API:

```python
@patch('requests.post')
def test_ai_query(self, mock_post):
    """Тест запроса к ИИ"""
    mock_post.return_value.status_code = 200
    result = query_hf_ai("Тест")
    self.assertIsNotNone(result)
```

## 🛠️ Настройка тестов

### Требования
```bash
pip install pytest pytest-cov pytest-mock
```

### Конфигурация pytest
Создайте файл `pytest.ini`:

```ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short
```

### Переменные окружения
```bash
# Для тестирования ИИ
export HF_TOKEN="test_token"

# Для тестирования базы данных
export TEST_DB_PATH="test_tasks.db"
```

## 📊 Покрытие кода

### Генерация отчёта
```bash
python -m pytest tests/ --cov=main --cov-report=html
```

### Просмотр отчёта
Откройте `htmlcov/index.html` в браузере.

### Целевое покрытие
- **Минимум**: 80%
- **Цель**: 90%
- **Идеал**: 95%

## 🐛 Отладка тестов

### Подробный вывод
```bash
python -m pytest tests/ -v -s
```

### Остановка на первой ошибке
```bash
python -m pytest tests/ -x
```

### Запуск только упавших тестов
```bash
python -m pytest tests/ --lf
```

### Отладка конкретного теста
```python
import pdb; pdb.set_trace()  # Точка останова
```

## 📝 Написание тестов

### Структура теста
```python
class TestFeature(unittest.TestCase):
    def setUp(self):
        """Настройка перед каждым тестом"""
        pass
    
    def tearDown(self):
        """Очистка после каждого теста"""
        pass
    
    def test_specific_functionality(self):
        """Описание того, что тестируется"""
        # Arrange - подготовка данных
        # Act - выполнение действия
        # Assert - проверка результата
        pass
```

### Лучшие практики

1. **Именование тестов**
   ```python
   def test_add_task_with_valid_data_returns_task_id(self):
   def test_add_task_with_empty_title_raises_error(self):
   ```

2. **Один тест - одна проверка**
   ```python
   def test_add_task_returns_id(self):
       # Только проверка ID
   
   def test_add_task_saves_to_database(self):
       # Только проверка сохранения
   ```

3. **Использование моков**
   ```python
   @patch('main.requests.post')
   def test_ai_query(self, mock_post):
       mock_post.return_value.status_code = 200
   ```

4. **Очистка ресурсов**
   ```python
   def tearDown(self):
       if os.path.exists(self.temp_file):
           os.remove(self.temp_file)
   ```

## 🔧 Тестовые данные

### Фикстуры
Создайте файл `tests/fixtures/test_data.py`:

```python
SAMPLE_TASKS = [
    {
        "title": "Тестовая задача 1",
        "description": "Описание",
        "color": "#FF0000",
        "deadline": "2024-12-31",
        "priority": 1
    },
    # ... другие задачи
]

SAMPLE_MOODS = [
    {"mood_type": "happy", "date": "2024-12-19"},
    {"mood_type": "tired", "date": "2024-12-18"},
]
```

### Использование фикстур
```python
def test_with_sample_data(self):
    for task_data in SAMPLE_TASKS:
        task_id = self.db.add_task(**task_data)
        self.assertIsNotNone(task_id)
```

## 🚨 Известные проблемы

### Tkinter в тестах
- Всегда вызывайте `root.destroy()` в `tearDown()`
- Используйте `root.withdraw()` для скрытия окон
- Избегайте создания множественных корневых окон

### Асинхронные операции
- Используйте `unittest.mock.patch` для моков
- Тестируйте колбэки отдельно от UI

### База данных
- Используйте временные файлы для тестов
- Очищайте данные после каждого теста

## 📈 Метрики качества

### Покрытие кода
- **main.py**: >90%
- **database.py**: >95%
- **Общее**: >85%

### Время выполнения
- **Unit тесты**: <1 секунды
- **Integration тесты**: <5 секунд
- **Все тесты**: <30 секунд

### Надёжность
- **Стабильность**: >99%
- **Повторяемость**: 100%
- **Изоляция**: Каждый тест независим

## 🔄 CI/CD

### GitHub Actions
```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.8
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: python -m pytest tests/
```

### Локальная проверка
```bash
# Перед коммитом
python -m pytest tests/ --cov=main
python -m flake8 main.py database.py
python -m black --check main.py database.py
```

## 📚 Полезные ресурсы

- [pytest Documentation](https://docs.pytest.org/)
- [unittest Documentation](https://docs.python.org/3/library/unittest.html)
- [Mock Documentation](https://docs.python.org/3/library/unittest.mock.html)
- [Testing Best Practices](https://docs.python-guide.org/writing/tests/)

---

**Помните: хорошие тесты - это инвестиция в будущее проекта!** 🧪✨
