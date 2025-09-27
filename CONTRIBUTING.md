# 🤝 Руководство по участию в проекте

Спасибо за интерес к участию в разработке Smart To-Do List! Это руководство поможет вам внести свой вклад в проект.

## 📋 Содержание

- [Как внести вклад](#как-внести-вклад)
- [Настройка среды разработки](#настройка-среды-разработки)
- [Процесс разработки](#процесс-разработки)
- [Стандарты кода](#стандарты-кода)
- [Тестирование](#тестирование)
- [Создание Pull Request](#создание-pull-request)
- [Сообщение об ошибках](#сообщение-об-ошибках)
- [Предложение новых функций](#предложение-новых-функций)

## 🚀 Как внести вклад

### Типы вкладов

1. **🐛 Исправление ошибок** - исправление найденных проблем
2. **✨ Новые функции** - добавление новой функциональности
3. **📚 Документация** - улучшение README, комментариев, примеров
4. **🎨 Улучшения UI/UX** - улучшение интерфейса и пользовательского опыта
5. **⚡ Оптимизация** - улучшение производительности
6. **🧪 Тесты** - добавление или улучшение тестов

## 🛠️ Настройка среды разработки

### Требования

- Python 3.8+
- Git
- Текстовый редактор (VS Code, PyCharm, Vim и т.д.)

### Шаги настройки

1. **Форкните репозиторий**
   ```bash
   # На GitHub нажмите кнопку "Fork"
   ```

2. **Клонируйте ваш форк**
   ```bash
   git clone https://github.com/YOUR_USERNAME/todo_app.git
   cd todo_app
   ```

3. **Добавьте upstream репозиторий**
   ```bash
   git remote add upstream https://github.com/ORIGINAL_OWNER/todo_app.git
   ```

4. **Создайте виртуальное окружение**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Linux/Mac
   source .venv/bin/activate
   ```

5. **Установите зависимости**
   ```bash
   pip install -r requirements.txt
   ```

6. **Создайте файл secrets.py**
   ```python
   HF_TOKEN = "your_test_token_here"
   ```

7. **Запустите приложение**
   ```bash
   python main.py
   ```

## 🔄 Процесс разработки

### 1. Создание ветки

```bash
# Обновите main ветку
git checkout main
git pull upstream main

# Создайте новую ветку
git checkout -b feature/your-feature-name
# или
git checkout -b fix/your-bug-fix
```

### 2. Внесение изменений

- Делайте небольшие, логически завершённые изменения
- Один PR = одна функция/исправление
- Коммитьте часто с понятными сообщениями

### 3. Тестирование

```bash
# Запустите приложение
python main.py

# Проверьте все функции
# Убедитесь, что нет ошибок в консоли
```

### 4. Коммиты

```bash
# Добавьте изменения
git add .

# Сделайте коммит
git commit -m "feat: add new theme switcher button"
# или
git commit -m "fix: resolve layout issues on window resize"
```

### 5. Отправка изменений

```bash
# Отправьте ветку
git push origin feature/your-feature-name

# Создайте Pull Request на GitHub
```

## 📝 Стандарты кода

### Python стиль

Следуйте [PEP 8](https://pep8.org/):

```python
# Хорошо
def create_task_widget(self, task, is_stale=False):
    """Создаёт виджет задачи с современным дизайном."""
    frame = tk.Frame(
        self.scrollable_frame, 
        bg=self.current_theme.TASK_BG,
        relief="flat"
    )
    return frame

# Плохо
def create_task_widget(self,task,is_stale=False):
    frame=tk.Frame(self.scrollable_frame,bg=self.current_theme.TASK_BG,relief="flat")
    return frame
```

### Именование

- **Функции и переменные**: `snake_case`
- **Классы**: `PascalCase`
- **Константы**: `UPPER_CASE`
- **Приватные методы**: `_leading_underscore`

```python
# Хорошо
class TodoApp:
    PRIMARY_BG = "#0f0f23"
    
    def _update_theme(self):
        pass
    
    def create_task_widget(self):
        pass

# Плохо
class todoApp:
    primary_bg = "#0f0f23"
    
    def updateTheme(self):
        pass
```

### Комментарии

```python
# Хорошо
def toggle_theme(self):
    """Переключение между тёмной и светлой темой."""
    if self.current_theme == DARK_THEME:
        self.current_theme = LIGHT_THEME
    else:
        self.current_theme = DARK_THEME
    
    # Обновляем все цвета
    self.update_theme()

# Плохо
def toggle_theme(self):
    # переключает тему
    if self.current_theme == DARK_THEME:
        self.current_theme = LIGHT_THEME
    else:
        self.current_theme = DARK_THEME
    self.update_theme()
```

### Документация

- Добавляйте docstrings для всех функций
- Обновляйте README при добавлении новых функций
- Комментируйте сложную логику

## 🧪 Тестирование

### Ручное тестирование

1. **Основной функционал**
   - Создание, редактирование, удаление задач
   - Переключение тем
   - Работа с Pomodoro таймером
   - ИИ-чат

2. **Граничные случаи**
   - Пустые поля
   - Очень длинные тексты
   - Изменение размера окна
   - Отсутствие интернета

3. **Разные темы**
   - Проверьте все элементы в тёмной теме
   - Проверьте все элементы в светлой теме

### Автоматическое тестирование

```python
# tests/test_tasks.py
import unittest
from main import TodoApp
import tkinter as tk

class TestTodoApp(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.app = TodoApp(self.root)
    
    def test_task_creation(self):
        # Тест создания задачи
        pass
    
    def test_theme_switching(self):
        # Тест переключения тем
        pass

if __name__ == '__main__':
    unittest.main()
```

## 📤 Создание Pull Request

### Шаблон PR

```markdown
## Описание
Краткое описание изменений

## Тип изменений
- [ ] Исправление ошибки
- [ ] Новая функция
- [ ] Улучшение документации
- [ ] Рефакторинг
- [ ] Тесты

## Что изменено
- Пункт 1
- Пункт 2
- Пункт 3

## Как тестировать
1. Шаг 1
2. Шаг 2
3. Шаг 3

## Скриншоты (если применимо)
Добавьте скриншоты до и после

## Чек-лист
- [ ] Код следует стандартам проекта
- [ ] Добавлены тесты
- [ ] Обновлена документация
- [ ] Нет конфликтов с main
- [ ] Протестировано в обеих темах
```

### Процесс ревью

1. **Автоматические проверки**
   - Код компилируется без ошибок
   - Нет синтаксических ошибок
   - Приложение запускается

2. **Ручной ревью**
   - Код читаемый и понятный
   - Следует стандартам проекта
   - Нет дублирования кода
   - Правильная обработка ошибок

3. **Тестирование**
   - Функция работает как ожидается
   - Нет регрессий в существующем функционале
   - Работает в обеих темах

## 🐛 Сообщение об ошибках

### Шаблон Issue

```markdown
## Описание ошибки
Краткое описание проблемы

## Шаги для воспроизведения
1. Перейдите к '...'
2. Нажмите на '...'
3. Прокрутите до '...'
4. Увидите ошибку

## Ожидаемое поведение
Что должно было произойти

## Фактическое поведение
Что произошло на самом деле

## Скриншоты
Если применимо, добавьте скриншоты

## Информация о системе
- ОС: [например, Windows 10]
- Python: [например, 3.9.0]
- Версия приложения: [например, 2.0.0]

## Дополнительная информация
Любая другая информация об ошибке
```

## 💡 Предложение новых функций

### Шаблон Feature Request

```markdown
## Описание функции
Краткое описание предлагаемой функции

## Проблема
Какую проблему решает эта функция?

## Предлагаемое решение
Подробное описание того, как должна работать функция

## Альтернативы
Какие альтернативные решения вы рассматривали?

## Дополнительная информация
Любая другая информация, скриншоты или ссылки
```

## 📚 Ресурсы

### Документация
- [Python 3.8+ Documentation](https://docs.python.org/3/)
- [Tkinter Documentation](https://docs.python.org/3/library/tkinter.html)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [Hugging Face API](https://huggingface.co/docs/api-inference)

### Инструменты
- [PEP 8 Checker](https://pep8online.com/)
- [Python Code Formatter (Black)](https://black.readthedocs.io/)
- [Linter (Flake8)](https://flake8.pycqa.org/)

### Полезные ссылки
- [GitHub Flow](https://guides.github.com/introduction/flow/)
- [Conventional Commits](https://www.conventionalcommits.org/)
- [Semantic Versioning](https://semver.org/)

## 🎯 Roadmap

### Приоритетные задачи
1. **Тестирование** - добавление unit тестов
2. **Документация** - улучшение документации API
3. **Производительность** - оптимизация загрузки
4. **Доступность** - улучшение accessibility

### Долгосрочные цели
1. **Веб-версия** - портирование на веб
2. **Мобильное приложение** - версия для смартфонов
3. **Синхронизация** - облачная синхронизация
4. **Плагины** - система расширений

## 📞 Контакты

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **Email**: your-email@example.com

---

**Спасибо за ваш вклад в развитие проекта!** 🙏✨
