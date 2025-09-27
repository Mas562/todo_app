#!/usr/bin/env python3
"""
Скрипт для резервного копирования базы данных Smart To-Do List
"""

import os
import shutil
import sqlite3
from datetime import datetime
import json

def backup_database(db_path="tasks.db", backup_dir="backups"):
    """
    Создаёт резервную копию базы данных
    
    Args:
        db_path (str): Путь к файлу базы данных
        backup_dir (str): Папка для резервных копий
    """
    
    # Создаём папку для резервных копий
    os.makedirs(backup_dir, exist_ok=True)
    
    # Проверяем существование базы данных
    if not os.path.exists(db_path):
        print(f"❌ База данных {db_path} не найдена!")
        return False
    
    # Создаём имя файла с датой и временем
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"tasks_backup_{timestamp}.db"
    backup_path = os.path.join(backup_dir, backup_filename)
    
    try:
        # Копируем файл базы данных
        shutil.copy2(db_path, backup_path)
        print(f"✅ Резервная копия создана: {backup_path}")
        
        # Создаём JSON с метаданными
        metadata = {
            "backup_date": datetime.now().isoformat(),
            "original_file": db_path,
            "backup_file": backup_path,
            "file_size": os.path.getsize(backup_path)
        }
        
        metadata_file = backup_path.replace(".db", "_metadata.json")
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Метаданные сохранены: {metadata_file}")
        
        # Очищаем старые резервные копии (оставляем последние 5)
        cleanup_old_backups(backup_dir)
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при создании резервной копии: {e}")
        return False

def cleanup_old_backups(backup_dir, keep_count=5):
    """
    Удаляет старые резервные копии, оставляя только последние
    
    Args:
        backup_dir (str): Папка с резервными копиями
        keep_count (int): Количество копий для сохранения
    """
    
    try:
        # Получаем список всех файлов .db в папке
        backup_files = []
        for filename in os.listdir(backup_dir):
            if filename.endswith('.db') and filename.startswith('tasks_backup_'):
                file_path = os.path.join(backup_dir, filename)
                backup_files.append((file_path, os.path.getmtime(file_path)))
        
        # Сортируем по времени изменения (новые первыми)
        backup_files.sort(key=lambda x: x[1], reverse=True)
        
        # Удаляем старые файлы
        for file_path, _ in backup_files[keep_count:]:
            try:
                os.remove(file_path)
                # Удаляем соответствующий файл метаданных
                metadata_file = file_path.replace(".db", "_metadata.json")
                if os.path.exists(metadata_file):
                    os.remove(metadata_file)
                print(f"🗑️ Удалена старая резервная копия: {os.path.basename(file_path)}")
            except Exception as e:
                print(f"⚠️ Не удалось удалить {file_path}: {e}")
                
    except Exception as e:
        print(f"⚠️ Ошибка при очистке старых копий: {e}")

def restore_database(backup_path, db_path="tasks.db"):
    """
    Восстанавливает базу данных из резервной копии
    
    Args:
        backup_path (str): Путь к файлу резервной копии
        db_path (str): Путь к файлу базы данных для восстановления
    """
    
    if not os.path.exists(backup_path):
        print(f"❌ Файл резервной копии {backup_path} не найден!")
        return False
    
    try:
        # Создаём резервную копию текущей базы данных
        if os.path.exists(db_path):
            current_backup = f"{db_path}.current_backup"
            shutil.copy2(db_path, current_backup)
            print(f"📋 Текущая база данных сохранена как: {current_backup}")
        
        # Восстанавливаем из резервной копии
        shutil.copy2(backup_path, db_path)
        print(f"✅ База данных восстановлена из: {backup_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при восстановлении: {e}")
        return False

def list_backups(backup_dir="backups"):
    """
    Показывает список доступных резервных копий
    
    Args:
        backup_dir (str): Папка с резервными копиями
    """
    
    if not os.path.exists(backup_dir):
        print(f"📁 Папка {backup_dir} не существует")
        return
    
    print(f"📋 Резервные копии в папке {backup_dir}:")
    print("-" * 60)
    
    backup_files = []
    for filename in os.listdir(backup_dir):
        if filename.endswith('.db') and filename.startswith('tasks_backup_'):
            file_path = os.path.join(backup_dir, filename)
            file_size = os.path.getsize(file_path)
            file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
            backup_files.append((filename, file_size, file_time))
    
    # Сортируем по времени (новые первыми)
    backup_files.sort(key=lambda x: x[2], reverse=True)
    
    for filename, size, time in backup_files:
        size_mb = size / (1024 * 1024)
        print(f"📄 {filename}")
        print(f"   Размер: {size_mb:.2f} МБ")
        print(f"   Дата: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print()

def main():
    """Основная функция скрипта"""
    
    import argparse
    
    parser = argparse.ArgumentParser(description="Управление резервными копиями Smart To-Do List")
    parser.add_argument("action", choices=["backup", "restore", "list"], 
                       help="Действие: backup, restore или list")
    parser.add_argument("--db", default="tasks.db", 
                       help="Путь к файлу базы данных")
    parser.add_argument("--backup-dir", default="backups", 
                       help="Папка для резервных копий")
    parser.add_argument("--backup-file", 
                       help="Файл резервной копии для восстановления")
    
    args = parser.parse_args()
    
    if args.action == "backup":
        backup_database(args.db, args.backup_dir)
    elif args.action == "restore":
        if not args.backup_file:
            print("❌ Для восстановления укажите --backup-file")
            return
        restore_database(args.backup_file, args.db)
    elif args.action == "list":
        list_backups(args.backup_dir)

if __name__ == "__main__":
    main()
