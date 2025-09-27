#!/usr/bin/env python3
"""
Тесты для системы управления задачами Smart To-Do List
"""

import unittest
import tempfile
import os
import tkinter as tk
from unittest.mock import patch, MagicMock
import sys

# Добавляем путь к основному модулю
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from database import Database
from main import TodoApp, DARK_THEME, LIGHT_THEME

class TestDatabase(unittest.TestCase):
    """Тесты для класса Database"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        # Создаём временную базу данных
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.db = Database(self.temp_db.name)
    
    def tearDown(self):
        """Очистка после каждого теста"""
        # Удаляем временную базу данных
        os.unlink(self.temp_db.name)
    
    def test_add_task(self):
        """Тест добавления задачи"""
        task_id = self.db.add_task(
            title="Тестовая задача",
            description="Описание тестовой задачи",
            color="#FF0000",
            deadline="2024-12-31",
            priority=1
        )
        
        self.assertIsNotNone(task_id)
        self.assertGreater(task_id, 0)
    
    def test_get_tasks(self):
        """Тест получения задач"""
        # Добавляем тестовую задачу
        self.db.add_task("Задача 1", "", "#FF0000", None, 2)
        self.db.add_task("Задача 2", "Описание", "#00FF00", "2024-12-31", 1)
        
        # Получаем все задачи
        tasks = self.db.get_tasks()
        self.assertEqual(len(tasks), 2)
        
        # Проверяем содержимое
        self.assertEqual(tasks[0]['title'], "Задача 1")
        self.assertEqual(tasks[1]['title'], "Задача 2")
        self.assertEqual(tasks[1]['description'], "Описание")
    
    def test_toggle_task(self):
        """Тест переключения статуса задачи"""
        task_id = self.db.add_task("Тестовая задача", "", "#FF0000", None, 2)
        
        # Проверяем, что задача не выполнена
        tasks = self.db.get_tasks()
        self.assertFalse(tasks[0]['completed'])
        
        # Переключаем статус
        self.db.toggle_task(task_id, True)
        
        # Проверяем, что задача выполнена
        tasks = self.db.get_tasks()
        self.assertTrue(tasks[0]['completed'])
    
    def test_delete_task(self):
        """Тест удаления задачи"""
        task_id = self.db.add_task("Тестовая задача", "", "#FF0000", None, 2)
        
        # Проверяем, что задача существует
        tasks = self.db.get_tasks()
        self.assertEqual(len(tasks), 1)
        
        # Удаляем задачу
        self.db.delete_task(task_id)
        
        # Проверяем, что задача удалена
        tasks = self.db.get_tasks()
        self.assertEqual(len(tasks), 0)
    
    def test_get_weekly_stats(self):
        """Тест получения еженедельной статистики"""
        # Добавляем тестовые задачи
        task_id = self.db.add_task("Задача 1", "", "#FF0000", None, 2)
        self.db.toggle_task(task_id, True)
        
        # Получаем статистику
        stats = self.db.get_weekly_stats()
        self.assertIsInstance(stats, list)
    
    def test_user_profile(self):
        """Тест профиля пользователя"""
        # Получаем начальный профиль
        profile = self.db.get_profile()
        self.assertEqual(profile['level'], 'Новичок')
        self.assertEqual(profile['total_points'], 0)
        
        # Обновляем профиль
        self.db.update_profile('Ученик', 100)
        profile = self.db.get_profile()
        self.assertEqual(profile['level'], 'Ученик')
        self.assertEqual(profile['total_points'], 100)

class TestTodoApp(unittest.TestCase):
    """Тесты для класса TodoApp"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        # Создаём временную базу данных
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        
        # Создаём корневое окно Tkinter
        self.root = tk.Tk()
        self.root.withdraw()  # Скрываем окно для тестов
        
        # Создаём приложение с временной базой данных
        with patch('main.Database') as mock_db:
            mock_db.return_value = Database(self.temp_db.name)
            self.app = TodoApp(self.root)
    
    def tearDown(self):
        """Очистка после каждого теста"""
        self.root.destroy()
        os.unlink(self.temp_db.name)
    
    def test_theme_switching(self):
        """Тест переключения тем"""
        # Проверяем начальную тему
        self.assertEqual(self.app.current_theme, DARK_THEME)
        
        # Переключаем на светлую тему
        self.app.toggle_theme()
        self.assertEqual(self.app.current_theme, LIGHT_THEME)
        
        # Переключаем обратно на тёмную
        self.app.toggle_theme()
        self.assertEqual(self.app.current_theme, DARK_THEME)
    
    def test_task_creation(self):
        """Тест создания задачи"""
        # Добавляем задачу через базу данных
        task_id = self.app.db.add_task(
            title="Тестовая задача",
            description="Описание",
            color="#FF0000",
            deadline="2024-12-31",
            priority=1
        )
        
        # Проверяем, что задача создана
        tasks = self.app.db.get_tasks()
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]['title'], "Тестовая задача")
    
    def test_pomodoro_timer(self):
        """Тест Pomodoro таймера"""
        # Добавляем тестовую задачу
        task = {
            'id': 1,
            'title': 'Тестовая задача',
            'description': 'Описание',
            'color': '#FF0000',
            'deadline': None,
            'priority': 2,
            'completed': False,
            'created_at': '2024-12-19'
        }
        
        # Проверяем, что таймер не запущен
        self.assertFalse(self.app.pomodoro_running)
        self.assertEqual(self.app.pomodoro_seconds, 0)
    
    def test_motivation_system(self):
        """Тест системы мотивации"""
        # Проверяем обновление мотивации
        self.app.update_motivation()
        
        # Проверяем, что мотивационное сообщение обновилось
        self.assertIsNotNone(self.app.motivation_label.cget('text'))
    
    def test_chat_history(self):
        """Тест истории чата"""
        # Проверяем, что история чата инициализирована
        self.assertIsInstance(self.app.chat_history, list)
        self.assertEqual(len(self.app.chat_history), 0)
        
        # Добавляем сообщение в историю
        self.app.chat_history.append({"role": "user", "content": "Тест"})
        self.assertEqual(len(self.app.chat_history), 1)

class TestThemeSystem(unittest.TestCase):
    """Тесты для системы тем"""
    
    def test_dark_theme_properties(self):
        """Тест свойств тёмной темы"""
        self.assertEqual(DARK_THEME.name, "Тёмная")
        self.assertEqual(DARK_THEME.PRIMARY_BG, "#0f0f23")
        self.assertEqual(DARK_THEME.TASK_BG, "#1a1a2e")
        self.assertEqual(DARK_THEME.ACCENT_COLOR, "#00d4ff")
    
    def test_light_theme_properties(self):
        """Тест свойств светлой темы"""
        self.assertEqual(LIGHT_THEME.name, "Светлая")
        self.assertEqual(LIGHT_THEME.PRIMARY_BG, "#f8f9fa")
        self.assertEqual(LIGHT_THEME.TASK_BG, "#ffffff")
        self.assertEqual(LIGHT_THEME.ACCENT_COLOR, "#007bff")
    
    def test_theme_switching(self):
        """Тест переключения между темами"""
        # Создаём временное приложение
        root = tk.Tk()
        root.withdraw()
        
        with patch('main.Database') as mock_db:
            mock_db.return_value = MagicMock()
            app = TodoApp(root)
            
            # Проверяем начальную тему
            self.assertEqual(app.current_theme, DARK_THEME)
            
            # Переключаем тему
            app.toggle_theme()
            self.assertEqual(app.current_theme, LIGHT_THEME)
            
            # Переключаем обратно
            app.toggle_theme()
            self.assertEqual(app.current_theme, DARK_THEME)
        
        root.destroy()

class TestAISystem(unittest.TestCase):
    """Тесты для системы ИИ"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        self.root = tk.Tk()
        self.root.withdraw()
        
        with patch('main.Database') as mock_db:
            mock_db.return_value = MagicMock()
            self.app = TodoApp(self.root)
    
    def tearDown(self):
        """Очистка после каждого теста"""
        self.root.destroy()
    
    @patch('main.requests.post')
    def test_ai_query_success(self, mock_post):
        """Тест успешного запроса к ИИ"""
        # Настраиваем мок
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "Тестовый ответ ИИ"}}]
        }
        mock_post.return_value = mock_response
        
        # Тестируем запрос
        from main import query_hf_ai
        result = query_hf_ai("Тестовый вопрос")
        
        self.assertIsNotNone(result)
        self.assertIn("Тестовый ответ", result)
    
    @patch('main.requests.post')
    def test_ai_query_fallback(self, mock_post):
        """Тест fallback системы при ошибке ИИ"""
        # Настраиваем мок для ошибки
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_post.return_value = mock_response
        
        # Тестируем fallback
        from main import query_hf_ai
        result = query_hf_ai("Тестовый вопрос")
        
        self.assertIsNotNone(result)
        self.assertIsInstance(result, str)
    
    def test_fallback_response(self):
        """Тест локальных fallback ответов"""
        from main import get_fallback_response
        
        # Тестируем разные типы запросов
        greeting = get_fallback_response("Привет")
        self.assertIn("привет", greeting.lower())
        
        help_request = get_fallback_response("Помоги")
        self.assertIn("помощь", help_request.lower())
        
        motivation = get_fallback_response("Мотивация")
        self.assertIn("мотивац", motivation.lower())

class TestPomodoroSystem(unittest.TestCase):
    """Тесты для системы Pomodoro"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        self.root = tk.Tk()
        self.root.withdraw()
        
        with patch('main.Database') as mock_db:
            mock_db.return_value = MagicMock()
            self.app = TodoApp(self.root)
    
    def tearDown(self):
        """Очистка после каждого теста"""
        self.root.destroy()
    
    def test_pomodoro_initialization(self):
        """Тест инициализации Pomodoro"""
        self.assertFalse(self.app.pomodoro_running)
        self.assertEqual(self.app.pomodoro_seconds, 0)
        self.assertIsNone(self.app.pomodoro_timer_id)
    
    def test_pomodoro_session_counting(self):
        """Тест подсчёта сессий Pomodoro"""
        # Мокаем базу данных
        self.app.db.get_pomodoro_count.return_value = 3
        
        task = {'id': 1, 'title': 'Тест'}
        # Здесь можно добавить тест pomodoro_mode, но он требует UI

def run_tests():
    """Запуск всех тестов"""
    # Создаём тестовый набор
    test_suite = unittest.TestSuite()
    
    # Добавляем тесты
    test_suite.addTest(unittest.makeSuite(TestDatabase))
    test_suite.addTest(unittest.makeSuite(TestTodoApp))
    test_suite.addTest(unittest.makeSuite(TestThemeSystem))
    test_suite.addTest(unittest.makeSuite(TestAISystem))
    test_suite.addTest(unittest.makeSuite(TestPomodoroSystem))
    
    # Запускаем тесты
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    return result.wasSuccessful()

if __name__ == "__main__":
    print("🧪 ЗАПУСК ТЕСТОВ SMART TO-DO LIST")
    print("=" * 50)
    
    success = run_tests()
    
    if success:
        print("\n✅ Все тесты прошли успешно!")
    else:
        print("\n❌ Некоторые тесты не прошли!")
    
    sys.exit(0 if success else 1)
