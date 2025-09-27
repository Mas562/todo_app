#!/usr/bin/env python3
"""
Скрипт для экспорта данных Smart To-Do List в различные форматы
"""

import sqlite3
import json
import csv
import os
from datetime import datetime
import argparse

def export_to_json(db_path="tasks.db", output_file="tasks_export.json"):
    """
    Экспортирует данные в JSON формат
    
    Args:
        db_path (str): Путь к файлу базы данных
        output_file (str): Имя выходного файла
    """
    
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Получаем все данные
        export_data = {
            "export_date": datetime.now().isoformat(),
            "tasks": [],
            "pomodoro_sessions": [],
            "moods": [],
            "user_profile": {}
        }
        
        # Экспортируем задачи
        cursor.execute("SELECT * FROM tasks ORDER BY created_at")
        tasks = cursor.fetchall()
        for task in tasks:
            export_data["tasks"].append(dict(task))
        
        # Экспортируем Pomodoro сессии
        cursor.execute("SELECT * FROM pomodoro_sessions ORDER BY session_date")
        sessions = cursor.fetchall()
        for session in sessions:
            export_data["pomodoro_sessions"].append(dict(session))
        
        # Экспортируем настроения
        cursor.execute("SELECT * FROM moods ORDER BY date")
        moods = cursor.fetchall()
        for mood in moods:
            export_data["moods"].append(dict(mood))
        
        # Экспортируем профиль пользователя
        cursor.execute("SELECT * FROM user_profile LIMIT 1")
        profile = cursor.fetchone()
        if profile:
            export_data["user_profile"] = dict(profile)
        
        conn.close()
        
        # Сохраняем в файл
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Данные экспортированы в JSON: {output_file}")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при экспорте в JSON: {e}")
        return False

def export_to_csv(db_path="tasks.db", output_dir="export"):
    """
    Экспортирует данные в CSV формат
    
    Args:
        db_path (str): Путь к файлу базы данных
        output_dir (str): Папка для выходных файлов
    """
    
    try:
        os.makedirs(output_dir, exist_ok=True)
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Экспортируем задачи
        cursor.execute("SELECT * FROM tasks ORDER BY created_at")
        tasks = cursor.fetchall()
        
        if tasks:
            # Получаем названия колонок
            cursor.execute("PRAGMA table_info(tasks)")
            columns = [column[1] for column in cursor.fetchall()]
            
            with open(os.path.join(output_dir, "tasks.csv"), 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(columns)
                writer.writerows(tasks)
            print(f"✅ Задачи экспортированы: {output_dir}/tasks.csv")
        
        # Экспортируем Pomodoro сессии
        cursor.execute("SELECT * FROM pomodoro_sessions ORDER BY session_date")
        sessions = cursor.fetchall()
        
        if sessions:
            cursor.execute("PRAGMA table_info(pomodoro_sessions)")
            columns = [column[1] for column in cursor.fetchall()]
            
            with open(os.path.join(output_dir, "pomodoro_sessions.csv"), 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(columns)
                writer.writerows(sessions)
            print(f"✅ Pomodoro сессии экспортированы: {output_dir}/pomodoro_sessions.csv")
        
        # Экспортируем настроения
        cursor.execute("SELECT * FROM moods ORDER BY date")
        moods = cursor.fetchall()
        
        if moods:
            cursor.execute("PRAGMA table_info(moods)")
            columns = [column[1] for column in cursor.fetchall()]
            
            with open(os.path.join(output_dir, "moods.csv"), 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(columns)
                writer.writerows(moods)
            print(f"✅ Настроения экспортированы: {output_dir}/moods.csv")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при экспорте в CSV: {e}")
        return False

def export_to_txt(db_path="tasks.db", output_file="tasks_export.txt"):
    """
    Экспортирует данные в текстовый формат
    
    Args:
        db_path (str): Путь к файлу базы данных
        output_file (str): Имя выходного файла
    """
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write("ЭКСПОРТ ДАННЫХ SMART TO-DO LIST\n")
            f.write("=" * 60 + "\n")
            f.write(f"Дата экспорта: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Экспортируем задачи
            f.write("ЗАДАЧИ\n")
            f.write("-" * 30 + "\n")
            cursor.execute("SELECT * FROM tasks ORDER BY created_at")
            tasks = cursor.fetchall()
            
            for i, task in enumerate(tasks, 1):
                f.write(f"{i}. {task[1]}\n")  # title
                if task[2]:  # description
                    f.write(f"   Описание: {task[2]}\n")
                if task[4]:  # deadline
                    f.write(f"   Дедлайн: {task[4]}\n")
                f.write(f"   Приоритет: {task[5]}\n")
                f.write(f"   Выполнено: {'Да' if task[6] else 'Нет'}\n")
                f.write(f"   Создано: {task[7]}\n\n")
            
            # Экспортируем статистику
            f.write("\nСТАТИСТИКА\n")
            f.write("-" * 30 + "\n")
            
            cursor.execute("SELECT COUNT(*) FROM tasks")
            total_tasks = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM tasks WHERE completed = 1")
            completed_tasks = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM pomodoro_sessions")
            total_sessions = cursor.fetchone()[0]
            
            f.write(f"Всего задач: {total_tasks}\n")
            f.write(f"Выполнено задач: {completed_tasks}\n")
            f.write(f"Процент выполнения: {(completed_tasks/total_tasks*100) if total_tasks > 0 else 0:.1f}%\n")
            f.write(f"Pomodoro сессий: {total_sessions}\n")
            
            # Экспортируем профиль пользователя
            cursor.execute("SELECT * FROM user_profile LIMIT 1")
            profile = cursor.fetchone()
            if profile:
                f.write(f"\nПРОФИЛЬ ПОЛЬЗОВАТЕЛЯ\n")
                f.write("-" * 30 + "\n")
                f.write(f"Уровень: {profile[1]}\n")
                f.write(f"Очки: {profile[2]}\n")
        
        conn.close()
        print(f"✅ Данные экспортированы в текстовый формат: {output_file}")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при экспорте в текстовый формат: {e}")
        return False

def get_statistics(db_path="tasks.db"):
    """
    Получает статистику по данным
    
    Args:
        db_path (str): Путь к файлу базы данных
    """
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("📊 СТАТИСТИКА ДАННЫХ")
        print("=" * 40)
        
        # Статистика задач
        cursor.execute("SELECT COUNT(*) FROM tasks")
        total_tasks = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM tasks WHERE completed = 1")
        completed_tasks = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM tasks WHERE completed = 0")
        active_tasks = cursor.fetchone()[0]
        
        print(f"📋 Задачи:")
        print(f"   Всего: {total_tasks}")
        print(f"   Выполнено: {completed_tasks}")
        print(f"   Активных: {active_tasks}")
        print(f"   Процент выполнения: {(completed_tasks/total_tasks*100) if total_tasks > 0 else 0:.1f}%")
        
        # Статистика по приоритетам
        cursor.execute("SELECT priority, COUNT(*) FROM tasks GROUP BY priority")
        priorities = cursor.fetchall()
        
        print(f"\n⭐ Приоритеты:")
        for priority, count in priorities:
            priority_name = {1: "Высокий", 2: "Средний", 3: "Низкий"}.get(priority, "Неизвестный")
            print(f"   {priority_name}: {count}")
        
        # Статистика Pomodoro
        cursor.execute("SELECT COUNT(*) FROM pomodoro_sessions")
        total_sessions = cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(duration) FROM pomodoro_sessions")
        total_time = cursor.fetchone()[0] or 0
        
        print(f"\n🍅 Pomodoro:")
        print(f"   Сессий: {total_sessions}")
        print(f"   Общее время: {total_time} минут ({total_time/60:.1f} часов)")
        
        # Статистика настроений
        cursor.execute("SELECT COUNT(*) FROM moods")
        mood_entries = cursor.fetchone()[0]
        
        print(f"\n😊 Настроения:")
        print(f"   Записей: {mood_entries}")
        
        # Профиль пользователя
        cursor.execute("SELECT * FROM user_profile LIMIT 1")
        profile = cursor.fetchone()
        if profile:
            print(f"\n👤 Профиль:")
            print(f"   Уровень: {profile[1]}")
            print(f"   Очки: {profile[2]}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка при получении статистики: {e}")

def main():
    """Основная функция скрипта"""
    
    parser = argparse.ArgumentParser(description="Экспорт данных Smart To-Do List")
    parser.add_argument("format", choices=["json", "csv", "txt", "stats"], 
                       help="Формат экспорта: json, csv, txt или stats")
    parser.add_argument("--db", default="tasks.db", 
                       help="Путь к файлу базы данных")
    parser.add_argument("--output", 
                       help="Имя выходного файла (для json и txt)")
    parser.add_argument("--output-dir", default="export", 
                       help="Папка для выходных файлов (для csv)")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.db):
        print(f"❌ База данных {args.db} не найдена!")
        return
    
    if args.format == "json":
        output_file = args.output or f"tasks_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        export_to_json(args.db, output_file)
    elif args.format == "csv":
        export_to_csv(args.db, args.output_dir)
    elif args.format == "txt":
        output_file = args.output or f"tasks_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        export_to_txt(args.db, output_file)
    elif args.format == "stats":
        get_statistics(args.db)

if __name__ == "__main__":
    main()
