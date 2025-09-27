#!/usr/bin/env python3
"""
Скрипт установки Smart To-Do List
"""

import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path

def check_python_version():
    """Проверяет версию Python"""
    if sys.version_info < (3, 8):
        print("❌ Требуется Python 3.8 или выше!")
        print(f"   Текущая версия: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} - OK")
    return True

def check_dependencies():
    """Проверяет наличие необходимых модулей"""
    required_modules = ['tkinter', 'sqlite3', 'requests']
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module} - OK")
        except ImportError:
            missing_modules.append(module)
            print(f"❌ {module} - отсутствует")
    
    return missing_modules

def install_dependencies():
    """Устанавливает зависимости"""
    print("\n📦 Установка зависимостей...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Зависимости установлены успешно")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка при установке зависимостей: {e}")
        return False

def create_desktop_shortcut():
    """Создаёт ярлык на рабочем столе"""
    try:
        desktop = Path.home() / "Desktop"
        if not desktop.exists():
            desktop = Path.home() / "Рабочий стол"
        
        if desktop.exists():
            script_path = Path(__file__).parent.parent / "main.py"
            shortcut_path = desktop / "Smart To-Do List.bat"
            
            with open(shortcut_path, 'w', encoding='utf-8') as f:
                f.write(f'@echo off\n')
                f.write(f'cd /d "{script_path.parent}"\n')
                f.write(f'python main.py\n')
                f.write(f'pause\n')
            
            print(f"✅ Ярлык создан: {shortcut_path}")
            return True
    except Exception as e:
        print(f"⚠️ Не удалось создать ярлык: {e}")
    
    return False

def create_start_menu_shortcut():
    """Создаёт ярлык в меню Пуск (Windows)"""
    if platform.system() != "Windows":
        return False
    
    try:
        start_menu = Path.home() / "AppData" / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs"
        start_menu.mkdir(parents=True, exist_ok=True)
        
        script_path = Path(__file__).parent.parent / "main.py"
        shortcut_path = start_menu / "Smart To-Do List.bat"
        
        with open(shortcut_path, 'w', encoding='utf-8') as f:
            f.write(f'@echo off\n')
            f.write(f'cd /d "{script_path.parent}"\n')
            f.write(f'python main.py\n')
        
        print(f"✅ Ярлык в меню Пуск создан: {shortcut_path}")
        return True
    except Exception as e:
        print(f"⚠️ Не удалось создать ярлык в меню Пуск: {e}")
    
    return False

def create_config_file():
    """Создаёт файл конфигурации"""
    config_file = Path(__file__).parent.parent / "config.py"
    if not config_file.exists():
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                f.write('# Конфигурация Smart To-Do List\n')
                f.write('from config_example import *\n')
                f.write('\n# Настройте параметры под свои нужды\n')
            
            print(f"✅ Файл конфигурации создан: {config_file}")
            return True
        except Exception as e:
            print(f"⚠️ Не удалось создать файл конфигурации: {e}")
    
    return False

def create_secrets_template():
    """Создаёт шаблон файла secrets.py"""
    secrets_file = Path(__file__).parent.parent / "secrets.py"
    if not secrets_file.exists():
        try:
            with open(secrets_file, 'w', encoding='utf-8') as f:
                f.write('# Токены и секреты для Smart To-Do List\n')
                f.write('# Получите токен на https://huggingface.co/settings/tokens\n')
                f.write('HF_TOKEN = "your_token_here"\n')
            
            print(f"✅ Шаблон secrets.py создан: {secrets_file}")
            print("   Не забудьте добавить ваш токен Hugging Face!")
            return True
        except Exception as e:
            print(f"⚠️ Не удалось создать шаблон secrets.py: {e}")
    
    return False

def test_installation():
    """Тестирует установку"""
    print("\n🧪 Тестирование установки...")
    
    try:
        # Импортируем основные модули
        import main
        print("✅ Модуль main.py импортируется успешно")
        
        # Проверяем базу данных
        from database import Database
        db = Database()
        print("✅ База данных инициализируется успешно")
        
        print("✅ Установка прошла успешно!")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {e}")
        return False

def show_usage_instructions():
    """Показывает инструкции по использованию"""
    print("\n" + "="*60)
    print("🎉 УСТАНОВКА ЗАВЕРШЕНА!")
    print("="*60)
    print("\n📋 Как запустить приложение:")
    print("   1. Откройте командную строку в папке приложения")
    print("   2. Выполните: python main.py")
    print("   3. Или используйте созданный ярлык на рабочем столе")
    
    print("\n⚙️ Настройка ИИ-чата:")
    print("   1. Откройте файл secrets.py")
    print("   2. Замените 'your_token_here' на ваш токен Hugging Face")
    print("   3. Получить токен: https://huggingface.co/settings/tokens")
    
    print("\n📚 Документация:")
    print("   - README.md - основная документация")
    print("   - USAGE_EXAMPLES.md - примеры использования")
    print("   - FAQ.md - часто задаваемые вопросы")
    print("   - TECHNICAL_DETAILS.md - технические детали")
    
    print("\n🆘 Поддержка:")
    print("   - Создайте Issue в репозитории")
    print("   - Опишите проблему максимально подробно")
    
    print("\n✨ Приятного использования!")

def main():
    """Основная функция установки"""
    
    print("🚀 УСТАНОВКА SMART TO-DO LIST")
    print("="*40)
    
    # Проверяем версию Python
    if not check_python_version():
        return False
    
    # Проверяем зависимости
    print("\n🔍 Проверка зависимостей...")
    missing_modules = check_dependencies()
    
    if missing_modules:
        print(f"\n❌ Отсутствуют модули: {', '.join(missing_modules)}")
        print("   Установите их вручную или используйте pip install")
        return False
    
    # Устанавливаем зависимости
    if not install_dependencies():
        return False
    
    # Создаём файлы конфигурации
    print("\n⚙️ Создание файлов конфигурации...")
    create_config_file()
    create_secrets_template()
    
    # Создаём ярлыки
    print("\n🔗 Создание ярлыков...")
    create_desktop_shortcut()
    create_start_menu_shortcut()
    
    # Тестируем установку
    if not test_installation():
        return False
    
    # Показываем инструкции
    show_usage_instructions()
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n❌ Установка не удалась!")
        sys.exit(1)
    else:
        print("\n✅ Установка завершена успешно!")
        sys.exit(0)
