# main.py
import tkinter as tk
from tkinter import ttk, messagebox, colorchooser, scrolledtext
from datetime import datetime, date
import random
import threading
import time
import requests
import json
import os

# === Загрузка токена ===
try:
    from secrets import HF_TOKEN

    AI_CHAT_AVAILABLE = True
except ImportError:
    HF_TOKEN = None
    AI_CHAT_AVAILABLE = False
    print("⚠️ Файл secrets.py не найден. Чат с ИИ недоступен.")

from database import Database

# === СИСТЕМА ТЕМ ===
class Theme:
    def __init__(self, name, primary_bg, task_bg, border_color, accent_color, text_color, 
                 completed_color, chat_bg, success_color, warning_color, error_color):
        self.name = name
        self.PRIMARY_BG = primary_bg
        self.TASK_BG = task_bg
        self.BORDER_COLOR = border_color
        self.ACCENT_COLOR = accent_color
        self.TEXT_COLOR = text_color
        self.COMPLETED_COLOR = completed_color
        self.CHAT_BG = chat_bg
        self.SUCCESS_COLOR = success_color
        self.WARNING_COLOR = warning_color
        self.ERROR_COLOR = error_color

# Темы
DARK_THEME = Theme(
    "Тёмная",
    "#0f0f23", "#1a1a2e", "#16213e", "#00d4ff", "#e0e6ed",
    "#6c757d", "#16213e", "#00ff88", "#ffaa00", "#ff4757"
)

LIGHT_THEME = Theme(
    "Светлая", 
    "#f8f9fa", "#ffffff", "#e9ecef", "#007bff", "#212529",
    "#6c757d", "#f1f3f4", "#28a745", "#ffc107", "#dc3545"
)

# Текущая тема (по умолчанию тёмная)
CURRENT_THEME = DARK_THEME

# Современная палитра цветов
COLOR_PALETTE = [
    "#00d4ff", "#00ff88", "#ff6b6b", "#ffd93d",
    "#a8e6cf", "#ff8a80", "#b39ddb", "#81c784"
]

# Современные шрифты
FONT_TITLE = ("Segoe UI", 18, "bold")
FONT_TASK = ("Segoe UI", 13)
FONT_SMALL = ("Segoe UI", 11)
FONT_CHAT = ("Segoe UI", 12)
FONT_BUTTON = ("Segoe UI", 11, "bold")


def get_fallback_response(prompt: str) -> str:
    """Умная система fallback ответов, если ИИ недоступен"""
    prompt_lower = prompt.lower()
    
    # Приветствия
    if any(word in prompt_lower for word in ['привет', 'hello', 'hi', 'здравствуй', 'добрый день', 'добрый вечер']):
        return "Привет! Как дела? Чем могу помочь с твоими задачами? 😊"
    
    # Вопросы о состоянии
    elif any(word in prompt_lower for word in ['как дела', 'как ты', 'how are you', 'как поживаешь']):
        return "У меня всё отлично! Готов помочь тебе с планированием и мотивацией! 💪"
    
    # Просьбы о помощи
    elif any(word in prompt_lower for word in ['помощь', 'help', 'что делать', 'совет', 'подскажи', 'как быть']):
        return "Советую начать с самых важных задач! Разбей большие задачи на маленькие шаги. 🎯"
    
    # Мотивация и продуктивность
    elif any(word in prompt_lower for word in ['мотивация', 'motivation', 'лень', 'не хочу', 'устал', 'устала', 'сложно']):
        return "Понимаю! Попробуй технику Pomodoro - 25 минут работы, 5 минут отдыха. Это помогает! 🍅"
    
    # Планирование и задачи
    elif any(word in prompt_lower for word in ['план', 'планирование', 'задачи', 'список', 'организация', 'успех']):
        return "Отличная идея! Записывай все задачи, расставляй приоритеты и отмечай выполненные. Каждый шаг важен! 📝"
    
    # Время и дедлайны
    elif any(word in prompt_lower for word in ['время', 'дедлайн', 'срочно', 'быстро', 'спешить', 'опоздать']):
        return "Время - твой друг! Используй календарь, ставь напоминания и не откладывай важное на потом. ⏰"
    
    # Стресс и перегрузка
    elif any(word in prompt_lower for word in ['стресс', 'перегрузка', 'много дел', 'не успеваю', 'паника']):
        return "Дыши глубже! Раздели задачи на части, сделай перерыв и помни - ты справишься! 🌸"
    
    # Цели и мечты
    elif any(word in prompt_lower for word in ['цель', 'мечта', 'хочу', 'будущее', 'амбиции', 'достичь']):
        return "Мечты сбываются! Записывай цели, делай маленькие шаги каждый день. Ты ближе, чем думаешь! 🌟"
    
    # Благодарности
    elif any(word in prompt_lower for word in ['спасибо', 'thanks', 'благодарю', 'спасибо большое']):
        return "Пожалуйста! Рад помочь! Удачи с задачами! 🚀"
    
    # Вопросы о приложении
    elif any(word in prompt_lower for word in ['приложение', 'программа', 'функции', 'возможности', 'как пользоваться']):
        return "Это умное приложение для планирования! Создавай задачи, используй Pomodoro, отслеживай прогресс. Всё для твоей продуктивности! 📱"
    
    # Вопросы о Pomodoro
    elif any(word in prompt_lower for word in ['pomodoro', 'помидор', 'таймер', '25 минут', 'перерыв']):
        return "Pomodoro - это 25 минут фокуса + 5 минут отдыха! Помогает концентрироваться и не выгорать. Попробуй! 🍅"
    
    # Общие вопросы
    elif any(word in prompt_lower for word in ['что', 'как', 'почему', 'зачем', 'когда', 'где']):
        return "Отличный вопрос! Я здесь, чтобы помочь с планированием и мотивацией. Что именно тебя интересует? 🤔"
    
    # Короткие сообщения
    elif len(prompt.strip()) < 5:
        return "Привет! Напиши что-нибудь, и я помогу! 😊"
    
    # Все остальное
    else:
        return "Интересно! Расскажи больше о том, что тебя волнует. Я помогу с планированием и мотивацией! 💡"


def query_hf_ai_with_context(prompt: str, chat_history: list) -> str:
    """Функция с поддержкой контекста диалога"""
    if not HF_TOKEN:
        return "❌ Токен Hugging Face не настроен. Создайте secrets.py."

    # Используем тот же API endpoint, что и в C# коде
    API_URL = "https://router.huggingface.co/nebius/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {HF_TOKEN}",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    # Строим сообщения с контекстом
    messages = [
        {
            "role": "system",
            "content": "Ты — AI-ассистент для планирования задач и продуктивности. " +
                      "Отвечай вежливо, мотивирующе и полезно. " +
                      "Помогай с планированием, мотивацией и организацией задач. " +
                      "Давай практические советы по продуктивности. " +
                      "Сообщение должно быть лаконичным и вдохновляющим. " +
                      "Используй эмодзи для дружелюбности. " +
                      "Если не знаешь ответа — предложи общие принципы планирования."
        }
    ]
    
    # Добавляем историю диалога (последние 10 сообщений для экономии токенов)
    recent_history = chat_history[-10:] if len(chat_history) > 10 else chat_history
    messages.extend(recent_history)

    payload = {
        "messages": messages,
        "max_tokens": 250,
        "model": "deepseek-ai/DeepSeek-V3-0324-fast"
    }

    try:
        print(f"🤖 Запрос к DeepSeek с контекстом: {prompt}")
        response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
        print(f"📊 Статус ответа: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"📝 Сырой ответ: {result}")
            
            # Извлекаем ответ как в C# коде
            if "choices" in result and len(result["choices"]) > 0:
                text = result["choices"][0]["message"]["content"]
                print(f"📝 Извлеченный текст: '{text}'")
                
                if text and len(text.strip()) > 5:
                    print(f"✅ Успешный ответ: '{text}'")
                    return text.strip()
                else:
                    print("⚠️ Пустой ответ, используем fallback")
                    return get_fallback_response(prompt)
            else:
                print("⚠️ Неожиданный формат ответа, используем fallback")
                return get_fallback_response(prompt)
                
        elif response.status_code == 503:
            print("⏳ Модель загружается, используем fallback")
            return get_fallback_response(prompt)
        elif response.status_code == 429:
            print("⏳ Слишком много запросов")
            return "⏳ Слишком много запросов. Подождите минуту."
        else:
            print(f"❌ Ошибка API: {response.status_code} - {response.text[:100]}")
            return get_fallback_response(prompt)
            
    except requests.exceptions.Timeout:
        print("⏳ Таймаут запроса, используем fallback")
        return get_fallback_response(prompt)
    except Exception as e:
        print(f"❌ Исключение: {e}, пробуем старый API")
        return try_old_api_fallback(prompt)

def query_hf_ai(prompt: str) -> str:
    if not HF_TOKEN:
        return "❌ Токен Hugging Face не настроен. Создайте secrets.py."

    # Используем тот же API endpoint, что и в C# коде
    API_URL = "https://router.huggingface.co/nebius/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {HF_TOKEN}",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    # Структура как в C# коде
    payload = {
        "messages": [
            {
                "role": "system",
                "content": "Ты — AI-ассистент для планирования задач и продуктивности. " +
                          "Отвечай вежливо, мотивирующе и полезно. " +
                          "Помогай с планированием, мотивацией и организацией задач. " +
                          "Давай практические советы по продуктивности. " +
                          "Сообщение должно быть лаконичным и вдохновляющим. " +
                          "Используй эмодзи для дружелюбности. " +
                          "Если не знаешь ответа — предложи общие принципы планирования."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_tokens": 250,
        "model": "deepseek-ai/DeepSeek-V3-0324-fast"
    }

    try:
        print(f"🤖 Запрос к DeepSeek: {prompt}")
        response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
        print(f"📊 Статус ответа: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"📝 Сырой ответ: {result}")
            
            # Извлекаем ответ как в C# коде
            if "choices" in result and len(result["choices"]) > 0:
                text = result["choices"][0]["message"]["content"]
                print(f"📝 Извлеченный текст: '{text}'")
                
                if text and len(text.strip()) > 5:
                    print(f"✅ Успешный ответ: '{text}'")
                    return text.strip()
                else:
                    print("⚠️ Пустой ответ, используем fallback")
                    return get_fallback_response(prompt)
            else:
                print("⚠️ Неожиданный формат ответа, используем fallback")
                return get_fallback_response(prompt)
                
        elif response.status_code == 503:
            print("⏳ Модель загружается, используем fallback")
            return get_fallback_response(prompt)
        elif response.status_code == 429:
            print("⏳ Слишком много запросов")
            return "⏳ Слишком много запросов. Подождите минуту."
        else:
            print(f"❌ Ошибка API: {response.status_code} - {response.text[:100]}")
            return get_fallback_response(prompt)
            
    except requests.exceptions.Timeout:
        print("⏳ Таймаут запроса, используем fallback")
        return get_fallback_response(prompt)
    except Exception as e:
        print(f"❌ Исключение: {e}, пробуем старый API")
        return try_old_api_fallback(prompt)

def try_old_api_fallback(prompt: str) -> str:
    """Пробуем старый API как резервную модель"""
    if not HF_TOKEN:
        return get_fallback_response(prompt)
    
    # Используем старый API endpoint
    API_URL = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium"
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}

    payload = {
        "inputs": f"Human: {prompt}\nAI:",
        "parameters": {
            "max_new_tokens": 100,
            "temperature": 0.7,
            "return_full_text": False,
            "do_sample": True,
            "top_p": 0.9,
            "pad_token_id": 50256
        }
    }

    try:
        print(f"🤖 Запрос к старому API: {prompt}")
        response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
        print(f"📊 Статус старого API: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                text = result[0].get("generated_text", "").strip()
                if "AI:" in text:
                    text = text.split("AI:")[-1].strip()
                
                if text and len(text) > 5:
                    print(f"✅ Успешный ответ от старого API: '{text}'")
                    return text
        
        print("⚠️ Старый API не сработал, используем fallback")
        return get_fallback_response(prompt)
        
    except Exception as e:
        print(f"❌ Старый API исключение: {e}, используем fallback")
        return get_fallback_response(prompt)

def try_gpt2_fallback(prompt: str) -> str:
    """Пробуем GPT-2 как резервную модель"""
    if not HF_TOKEN:
        return get_fallback_response(prompt)
    
    API_URL = "https://api-inference.huggingface.co/models/gpt2"
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}

    payload = {
        "inputs": f"Вопрос: {prompt}\nОтвет:",
        "parameters": {
            "max_new_tokens": 50,
            "temperature": 0.7,
            "return_full_text": False,
            "do_sample": True,
            "top_p": 0.9
        }
    }

    try:
        print(f"🤖 Запрос к GPT-2: {prompt}")
        response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
        print(f"📊 Статус GPT-2: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                text = result[0].get("generated_text", "").strip()
                if "Ответ:" in text:
                    text = text.split("Ответ:")[-1].strip()
                
                if text and len(text) > 5:
                    print(f"✅ Успешный ответ от GPT-2: '{text}'")
                    return text
        
        print("⚠️ GPT-2 не сработал, используем fallback")
        return get_fallback_response(prompt)
        
    except Exception as e:
        print(f"❌ GPT-2 исключение: {e}, используем fallback")
        return get_fallback_response(prompt)

def query_hf_ai_old(prompt: str) -> str:
    """Старая версия с внешними API (отключена)"""
    if not HF_TOKEN:
        return "❌ Токен Hugging Face не настроен. Создайте secrets.py."

    # Сначала проверим валидность токена
    try:
        test_response = requests.get("https://huggingface.co/api/whoami", 
                                   headers={"Authorization": f"Bearer {HF_TOKEN}"}, 
                                   timeout=10)
        if test_response.status_code != 200:
            print(f"❌ Токен невалиден: {test_response.status_code}")
            return get_fallback_response(prompt)
    except Exception as e:
        print(f"❌ Ошибка проверки токена: {e}")
        return get_fallback_response(prompt)

    # Список моделей для попыток (в порядке приоритета)
    models = [
        "distilgpt2",
        "gpt2", 
        "t5-small",
        "microsoft/DialoGPT-small"
    ]
    
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}

    for model in models:
        API_URL = f"https://api-inference.huggingface.co/models/{model}"
        
        # Разные форматы для разных моделей
        if "t5" in model.lower():
            # T5 использует специальный формат
            inputs = f"question: {prompt} answer:"
            parameters = {
                "max_new_tokens": 50,
                "temperature": 0.7,
                "return_full_text": False,
                "do_sample": True
            }
        elif "DialoGPT" in model:
            inputs = f"Human: {prompt}\nAI:"
            parameters = {
                "max_new_tokens": 100,
                "temperature": 0.7,
                "return_full_text": False,
                "do_sample": True,
                "top_p": 0.9,
                "pad_token_id": 50256
            }
        elif "gpt2" in model.lower():
            # Для GPT-2 используем простой формат
            inputs = f"Вопрос: {prompt}\nОтвет:"
            parameters = {
                "max_new_tokens": 50,
                "temperature": 0.7,
                "return_full_text": False,
                "do_sample": True,
                "top_p": 0.9
            }
        else:
            # Для других моделей используем простой формат
            inputs = f"Вопрос: {prompt}\nОтвет:"
            parameters = {
                "max_new_tokens": 30,
                "temperature": 0.7,
                "return_full_text": False,
                "do_sample": True
            }

        payload = {
            "inputs": inputs,
            "parameters": parameters
        }

        try:
            print(f"🔄 Пробуем {model}...")
            response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
            print(f"📊 Статус {model}: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"📝 Ответ {model}: {result}")
                
                if isinstance(result, list) and len(result) > 0:
                    text = result[0].get("generated_text", "").strip()
                    print(f"📝 Текст {model}: '{text}'")
                    
                    # Очищаем ответ в зависимости от модели
                    if "AI:" in text:
                        text = text.split("AI:")[-1].strip()
                    elif "Ответ:" in text:
                        text = text.split("Ответ:")[-1].strip()
                    elif "answer:" in text.lower():
                        text = text.split("answer:")[-1].strip()
                    
                    if text and len(text) > 5:  # Проверяем, что ответ не пустой
                        print(f"✅ Успех с {model}: '{text}'")
                        return text
                    else:
                        print(f"⚠️ Пустой ответ от {model}")
                        
            elif response.status_code == 503:
                print(f"⏳ {model} загружается...")
                continue
            elif response.status_code == 429:
                print("⏳ Слишком много запросов")
                return "⏳ Слишком много запросов. Подождите минуту."
            else:
                print(f"❌ Ошибка {model}: {response.status_code} - {response.text[:100]}")
                continue
                
        except requests.exceptions.Timeout:
            print(f"⏳ Таймаут {model}")
            continue
        except Exception as e:
            print(f"❌ Исключение {model}: {e}")
            continue

    # Если все модели не сработали, используем простые ответы
    print(f"⚠️ Все внешние модели недоступны для запроса: '{prompt}'")
    return get_fallback_response(prompt)


class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ Smart To-Do List с ИИ-чатом")
        self.root.geometry("900x700")
        self.root.configure(bg=CURRENT_THEME.PRIMARY_BG)
        self.db = Database()

        self.pomodoro_running = False
        self.pomodoro_seconds = 0
        self.pomodoro_timer_id = None
        
        # История диалога для контекста
        self.chat_history = []
        
        # Текущая тема
        self.current_theme = CURRENT_THEME

        self.setup_ui()
        self.load_tasks()
        self.ask_mood_once()
        self.update_motivation()
        self.update_profile_display()

    def toggle_theme(self):
        """Переключение между тёмной и светлой темой"""
        if self.current_theme == DARK_THEME:
            self.current_theme = LIGHT_THEME
        else:
            self.current_theme = DARK_THEME
        
        # Обновляем все цвета
        self.update_theme()
        
    def update_theme(self):
        """Обновление всех элементов интерфейса под новую тему"""
        theme = self.current_theme
        
        # Обновляем основной фон
        self.root.configure(bg=theme.PRIMARY_BG)
        
        # Обновляем все виджеты
        self.update_widget_colors(self.root, theme)
        
        # Перезагружаем задачи для обновления цветов
        self.load_tasks()
        
    def update_widget_colors(self, widget, theme):
        """Рекурсивно обновляет цвета всех виджетов"""
        try:
            if isinstance(widget, tk.Frame):
                widget.configure(bg=theme.PRIMARY_BG)
            elif isinstance(widget, tk.Label):
                if widget.cget('text').startswith('✨'):
                    widget.configure(bg=theme.PRIMARY_BG, fg=theme.TEXT_COLOR)
                elif 'ИИ-коуч' in widget.cget('text'):
                    widget.configure(bg=theme.ACCENT_COLOR, fg="white")
                else:
                    widget.configure(bg=theme.PRIMARY_BG, fg=theme.TEXT_COLOR)
            elif isinstance(widget, tk.Button):
                # Сохраняем функциональные цвета кнопок
                pass
        except:
            pass
        
        # Рекурсивно обновляем дочерние виджеты
        for child in widget.winfo_children():
            self.update_widget_colors(child, theme)

    def setup_ui(self):
        # Верх: задачи
        top_frame = tk.Frame(self.root, bg=self.current_theme.PRIMARY_BG)
        top_frame.pack(pady=10, padx=20, fill='x')

        # Заголовок с кнопкой переключения темы
        header_frame = tk.Frame(top_frame, bg=self.current_theme.PRIMARY_BG)
        header_frame.pack(fill='x')
        
        title_label = tk.Label(header_frame, text="✨ Smart To-Do List с ИИ-чатом", 
                              font=FONT_TITLE, bg=self.current_theme.PRIMARY_BG, fg=self.current_theme.TEXT_COLOR)
        title_label.pack(side='left')
        
        # Кнопка переключения темы
        theme_btn = tk.Button(header_frame, text="🌙" if self.current_theme == DARK_THEME else "☀️", 
                             command=self.toggle_theme, bg=self.current_theme.ACCENT_COLOR, fg="white",
                             relief="flat", font=("Segoe UI", 12), cursor="hand2", bd=0,
                             activebackground=self.current_theme.ACCENT_COLOR, padx=10)
        theme_btn.pack(side='right')

        self.profile_label = tk.Label(top_frame, text="", font=("Segoe UI", 10, "bold"), 
                                     bg=self.current_theme.PRIMARY_BG, fg=self.current_theme.ACCENT_COLOR)
        self.profile_label.pack(pady=(0, 5))

        self.motivation_label = tk.Label(top_frame, text="Совет дня появится здесь", font=FONT_SMALL, 
                                        bg=self.current_theme.PRIMARY_BG, fg=self.current_theme.TEXT_COLOR)
        self.motivation_label.pack(pady=(5, 10))

        btn_frame = tk.Frame(top_frame, bg=self.current_theme.PRIMARY_BG)
        btn_frame.pack(pady=10, fill='x')
        
        # Современные кнопки с градиентным эффектом
        add_btn = tk.Button(btn_frame, text="➕ Новая задача", command=self.add_task_dialog, 
                           bg=self.current_theme.ACCENT_COLOR, fg="white", relief="flat", padx=20, pady=8,
                           font=FONT_BUTTON, cursor="hand2", bd=0,
                           activebackground="#0099cc", activeforeground="white")
        add_btn.pack(side='left', padx=8)
        
        stats_btn = tk.Button(btn_frame, text="📊 Статистика", command=self.show_stats, 
                             bg=self.current_theme.SUCCESS_COLOR, fg="white", relief="flat", padx=20, pady=8,
                             font=FONT_BUTTON, cursor="hand2", bd=0,
                             activebackground="#00cc66", activeforeground="white")
        stats_btn.pack(side='left', padx=8)

        # Список задач с фиксированным макетом
        self.task_frame = tk.Frame(self.root, bg=self.current_theme.PRIMARY_BG)
        self.task_frame.pack(pady=5, padx=20, fill='both', expand=True)

        self.canvas = tk.Canvas(self.task_frame, bg=self.current_theme.PRIMARY_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.task_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.current_theme.PRIMARY_BG)

        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        # Используем grid для стабильного макета
        self.canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Настраиваем веса для правильного растягивания
        self.task_frame.grid_rowconfigure(0, weight=1)
        self.task_frame.grid_columnconfigure(0, weight=1)

        # === СОВРЕМЕННЫЙ ЧАТ С ИИ ===
        chat_frame = tk.Frame(self.root, bg=self.current_theme.CHAT_BG, relief="flat", bd=0, 
                             highlightbackground=self.current_theme.BORDER_COLOR, highlightthickness=2)
        chat_frame.pack(pady=15, padx=20, fill='x')

        # Заголовок чата
        chat_header = tk.Frame(chat_frame, bg=self.current_theme.ACCENT_COLOR, height=40)
        chat_header.pack(fill='x')
        chat_header.pack_propagate(False)
        
        tk.Label(chat_header, text="💬 ИИ-коуч", bg=self.current_theme.ACCENT_COLOR, fg="white", 
                font=("Segoe UI", 14, "bold")).pack(pady=8)

        # Область чата с цветными смайликами
        self.chat_output = scrolledtext.ScrolledText(chat_frame, height=6, state='disabled', 
                                                   bg=self.current_theme.PRIMARY_BG, fg=self.current_theme.TEXT_COLOR, 
                                                   font=FONT_CHAT, wrap=tk.WORD, relief="flat", bd=0,
                                                   selectbackground=self.current_theme.ACCENT_COLOR, 
                                                   selectforeground="white")
        self.chat_output.pack(padx=15, pady=15, fill='x')

        # Поле ввода
        input_frame = tk.Frame(chat_frame, bg=self.current_theme.CHAT_BG)
        input_frame.pack(fill='x', padx=15, pady=(0, 15))

        self.chat_input = tk.Entry(input_frame, font=FONT_CHAT, bg=self.current_theme.PRIMARY_BG, 
                                  fg=self.current_theme.TEXT_COLOR, relief="flat", bd=0, 
                                  insertbackground=self.current_theme.TEXT_COLOR)
        self.chat_input.pack(side='left', fill='x', expand=True, ipady=8, padx=(0, 8))
        self.chat_input.bind("<Return>", lambda e: self.send_ai_message())

        send_btn = tk.Button(input_frame, text="Отправить", command=self.send_ai_message, 
                           bg=self.current_theme.SUCCESS_COLOR, fg="white", relief="flat", font=FONT_BUTTON,
                           cursor="hand2", bd=0, activebackground="#00cc66", padx=20)
        send_btn.pack(side='right')

        if not AI_CHAT_AVAILABLE:
            self.chat_output.config(state='normal')
            self.chat_output.insert(tk.END,
                                    "⚠️ Чтобы использовать чат, создайте файл secrets.py с токеном Hugging Face.\n")
            self.chat_output.config(state='disabled')

    def send_ai_message(self):
        user_text = self.chat_input.get().strip()
        if not user_text:
            return

        # Добавляем сообщение пользователя в историю
        self.chat_history.append({"role": "user", "content": user_text})

        self.chat_output.config(state='normal')
        self.chat_output.insert(tk.END, f"Вы: {user_text}\n")
        self.chat_output.insert(tk.END, "ИИ: Генерация...\n")
        self.chat_output.see(tk.END)
        self.chat_output.config(state='disabled')
        self.chat_input.delete(0, tk.END)
        self.root.update_idletasks()

        # Запуск в фоне, чтобы не зависал интерфейс
        threading.Thread(target=self._get_ai_response, args=(user_text,), daemon=True).start()

    def _get_ai_response(self, user_text):
        response = query_hf_ai_with_context(user_text, self.chat_history)
        # Добавляем ответ ИИ в историю
        self.chat_history.append({"role": "assistant", "content": response})
        # Обновление интерфейса из потока
        self.root.after(0, self._update_chat, response)

    def _update_chat(self, response):
        self.chat_output.config(state='normal')
        # Заменяем "Генерация..." на реальный ответ
        content = self.chat_output.get(1.0, tk.END)
        lines = content.strip().split('\n')
        if lines and lines[-1].startswith("ИИ: Генерация"):
            lines[-1] = f"ИИ: {response}"
        else:
            lines.append(f"ИИ: {response}")
        self.chat_output.delete(1.0, tk.END)
        
        # Добавляем текст с цветными смайликами
        for line in lines:
            self.add_colored_text(line + '\n')
        
        self.chat_output.config(state='disabled')
        self.chat_output.see(tk.END)
    
    def add_colored_text(self, text):
        """Добавляет текст с цветными смайликами"""
        # Словарь смайликов и их цветов
        emoji_colors = {
            '😊': '#ffd93d', '😄': '#ffd93d', '😃': '#ffd93d', '😁': '#ffd93d',
            '😆': '#ffd93d', '😅': '#ffd93d', '😂': '#ffd93d', '🤣': '#ffd93d',
            '😇': '#ffd93d', '🙂': '#ffd93d', '🙃': '#ffd93d', '😉': '#ffd93d',
            '😍': '#ff6b6b', '🥰': '#ff6b6b', '😘': '#ff6b6b', '😗': '#ff6b6b',
            '😚': '#ff6b6b', '😙': '#ff6b6b', '😋': '#ff6b6b', '😛': '#ff6b6b',
            '😜': '#ff6b6b', '🤪': '#ff6b6b', '😝': '#ff6b6b', '🤑': '#ffd93d',
            '🤗': '#a8e6cf', '🤭': '#a8e6cf', '🤫': '#a8e6cf', '🤔': '#a8e6cf',
            '🤐': '#a8e6cf', '🤨': '#a8e6cf', '😐': '#a8e6cf', '😑': '#a8e6cf',
            '😶': '#a8e6cf', '😏': '#a8e6cf', '😒': '#a8e6cf', '🙄': '#a8e6cf',
            '😬': '#a8e6cf', '🤥': '#a8e6cf', '😌': '#a8e6cf', '😔': '#a8e6cf',
            '😪': '#a8e6cf', '🤤': '#a8e6cf', '😴': '#a8e6cf', '😷': '#a8e6cf',
            '🤒': '#ff8a80', '🤕': '#ff8a80', '🤢': '#ff8a80', '🤮': '#ff8a80',
            '🤧': '#ff8a80', '🥵': '#ff8a80', '🥶': '#ff8a80', '🥴': '#ff8a80',
            '😵': '#ff8a80', '🤯': '#ff8a80', '🤠': '#ffd93d', '🥳': '#ffd93d',
            '😎': '#ffd93d', '🤓': '#ffd93d', '🧐': '#ffd93d', '😕': '#a8e6cf',
            '😟': '#a8e6cf', '🙁': '#a8e6cf', '☹️': '#a8e6cf', '😮': '#a8e6cf',
            '😯': '#a8e6cf', '😲': '#a8e6cf', '😳': '#ff6b6b', '🥺': '#ff6b6b',
            '😦': '#a8e6cf', '😧': '#a8e6cf', '😨': '#a8e6cf', '😰': '#a8e6cf',
            '😥': '#a8e6cf', '😢': '#a8e6cf', '😭': '#a8e6cf', '😱': '#ff6b6b',
            '😖': '#a8e6cf', '😣': '#a8e6cf', '😞': '#a8e6cf', '😓': '#a8e6cf',
            '😩': '#a8e6cf', '😫': '#a8e6cf', '🥱': '#a8e6cf', '😤': '#ff6b6b',
            '😡': '#ff6b6b', '😠': '#ff6b6b', '🤬': '#ff6b6b', '😈': '#b39ddb',
            '👿': '#b39ddb', '💀': '#6c757d', '☠️': '#6c757d', '💩': '#8d6e63',
            '🤡': '#ffd93d', '👹': '#ff6b6b', '👺': '#ff6b6b', '👻': '#b39ddb',
            '👽': '#a8e6cf', '👾': '#b39ddb', '🤖': '#81c784', '😺': '#ffd93d',
            '😸': '#ffd93d', '😹': '#ffd93d', '😻': '#ffd93d', '😼': '#ffd93d',
            '😽': '#ffd93d', '🙀': '#ffd93d', '😿': '#ffd93d', '😾': '#ffd93d',
            '💪': '#ff6b6b', '👈': '#ffd93d', '👉': '#ffd93d', '👆': '#ffd93d',
            '🖕': '#ffd93d', '👇': '#ffd93d', '☝️': '#ffd93d', '👍': '#a8e6cf',
            '👎': '#ff6b6b', '👌': '#a8e6cf', '✌️': '#a8e6cf', '🤞': '#a8e6cf',
            '🤟': '#a8e6cf', '🤘': '#a8e6cf', '🤙': '#a8e6cf', '👏': '#ffd93d',
            '🙌': '#ffd93d', '👐': '#ffd93d', '🤲': '#ffd93d', '🤝': '#ffd93d',
            '🙏': '#ffd93d', '✍️': '#ffd93d', '💅': '#ff6b6b', '🤳': '#ffd93d',
            '💪': '#ff6b6b', '🦾': '#ff6b6b', '🦿': '#ff6b6b', '🦵': '#ffd93d',
            '🦶': '#ffd93d', '👂': '#ffd93d', '🦻': '#ffd93d', '👃': '#ffd93d',
            '🧠': '#b39ddb', '🦷': '#ffffff', '🦴': '#ffffff', '👀': '#ffd93d',
            '👁️': '#ffd93d', '👅': '#ff6b6b', '👄': '#ff6b6b', '💋': '#ff6b6b',
            '🩸': '#ff6b6b', '💎': '#a8e6cf', '⚡': '#ffd93d', '🔥': '#ff6b6b',
            '💧': '#a8e6cf', '🌊': '#a8e6cf', '💨': '#a8e6cf', '💫': '#a8e6cf',
            '⭐': '#ffd93d', '🌟': '#ffd93d', '✨': '#ffd93d', '💥': '#ff6b6b',
            '💢': '#ff6b6b', '💯': '#a8e6cf', '💢': '#ff6b6b', '💯': '#a8e6cf',
            '🎉': '#ffd93d', '🎊': '#ffd93d', '🎈': '#ff6b6b', '🎁': '#ffd93d',
            '🏆': '#ffd93d', '🥇': '#ffd93d', '🥈': '#a8e6cf', '🥉': '#8d6e63',
            '🏅': '#ffd93d', '🎖️': '#ffd93d', '🏵️': '#ff6b6b', '🎗️': '#ff6b6b',
            '🎫': '#a8e6cf', '🎟️': '#a8e6cf', '🎪': '#ff6b6b', '🤹': '#ffd93d',
            '🎭': '#ff6b6b', '🩰': '#ff6b6b', '🎨': '#ff6b6b', '🎬': '#6c757d',
            '🎤': '#a8e6cf', '🎧': '#6c757d', '🎼': '#ffd93d', '🎵': '#ffd93d',
            '🎶': '#ffd93d', '🎹': '#8d6e63', '🥁': '#8d6e63', '🎷': '#ffd93d',
            '🎺': '#ffd93d', '🎸': '#ffd93d', '🪕': '#ffd93d', '🎻': '#ffd93d',
            '🪗': '#ffd93d', '🎲': '#6c757d', '♠️': '#000000', '♥️': '#ff6b6b',
            '♦️': '#ff6b6b', '♣️': '#000000', '♟️': '#6c757d', '🃏': '#ffd93d',
            '🀄': '#ff6b6b', '🎴': '#ffd93d', '🎯': '#ff6b6b', '🎳': '#ffd93d',
            '🎮': '#a8e6cf', '🕹️': '#6c757d', '🎰': '#ffd93d', '🧩': '#ffd93d',
            '🎲': '#6c757d', '♠️': '#000000', '♥️': '#ff6b6b', '♦️': '#ff6b6b',
            '♣️': '#000000', '♟️': '#6c757d', '🃏': '#ffd93d', '🀄': '#ff6b6b',
            '🎴': '#ffd93d', '🎯': '#ff6b6b', '🎳': '#ffd93d', '🎮': '#a8e6cf',
            '🕹️': '#6c757d', '🎰': '#ffd93d', '🧩': '#ffd93d'
        }
        
        # Разбиваем текст на части и добавляем с цветами
        parts = text.split()
        for i, part in enumerate(parts):
            if i > 0:
                self.chat_output.insert(tk.END, ' ')
            
            # Проверяем, содержит ли часть смайлик
            has_emoji = False
            for emoji, color in emoji_colors.items():
                if emoji in part:
                    # Добавляем смайлик с цветом
                    start = self.chat_output.index(tk.END + '-1c')
                    self.chat_output.insert(tk.END, part)
                    end = self.chat_output.index(tk.END + '-1c')
                    self.chat_output.tag_add(f"emoji_{i}", start, end)
                    self.chat_output.tag_config(f"emoji_{i}", foreground=color)
                    has_emoji = True
                    break
            
            if not has_emoji:
                self.chat_output.insert(tk.END, part)

    # ... остальные методы (load_tasks, create_task_widget, add_task_dialog и т.д.) остаются БЕЗ ИЗМЕНЕНИЙ ...

    # Вставьте СЮДА весь код из предыдущего main.py начиная с `def load_tasks(self):`
    # и до конца класса (включая show_stats), НО БЕЗ дублирования setup_ui и __init__

    # Чтобы не было ошибки, я вставлю их ниже кратко (без изменений)

    def load_tasks(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        all_tasks = self.db.get_tasks()
        stale_tasks = {t['id']: t for t in self.db.get_stale_tasks(days=7)}
        active_tasks = [t for t in all_tasks if not t['completed']]

        for task in active_tasks:
            if task['id'] in stale_tasks:
                self.create_task_widget(task, is_stale=True)

        for task in all_tasks:
            if task['id'] not in stale_tasks:
                self.create_task_widget(task, is_stale=False)

        if not all_tasks:
            tk.Label(self.scrollable_frame, text="Нет задач. Отличная работа! 🎉", 
                    bg=self.current_theme.PRIMARY_BG, font=FONT_TASK).pack(pady=20)

    def create_task_widget(self, task, is_stale=False):
        # Современная карточка с тенью
        frame = tk.Frame(self.scrollable_frame, bg=self.current_theme.TASK_BG, relief="flat", bd=0,
                         highlightbackground=self.current_theme.BORDER_COLOR, highlightthickness=2)
        frame.pack(fill='x', pady=6, padx=8)
        
        # Добавляем эффект тени через дополнительный фрейм
        shadow_frame = tk.Frame(self.scrollable_frame, bg="#000000", height=2)
        shadow_frame.pack(fill='x', padx=(10, 6), pady=(0, 4))

        # Цветная полоса слева
        color_bar = tk.Frame(frame, bg=task['color'], width=6, relief="flat")
        color_bar.pack(side='left', fill='y', padx=(0, 2))

        content = tk.Frame(frame, bg=self.current_theme.TASK_BG)
        content.pack(side='left', fill='x', expand=True, padx=12, pady=12)

        title_text = task['title']
        if task['completed']:
            title_text = "✓ " + title_text
        elif is_stale:
            title_text = "💔 Ты забыл(а) про меня? " + title_text

        title_fg = self.current_theme.COMPLETED_COLOR if task['completed'] else (self.current_theme.TEXT_COLOR if not is_stale else "#E74C3C")
        title_label = tk.Label(content, text=title_text, font=FONT_TASK, bg=self.current_theme.TASK_BG, fg=title_fg, anchor='w',
                               wraplength=600)
        title_label.pack(anchor='w')

        if task['description']:
            desc_label = tk.Label(content, text=task['description'], font=FONT_SMALL, bg=self.current_theme.TASK_BG, fg="#718096",
                                  anchor='w', wraplength=600)
            desc_label.pack(anchor='w')

        meta = []
        if task['deadline']:
            meta.append(f"📅 {task['deadline']}")
        if task['priority'] == 1:
            meta.append("❗ Высокий приоритет")
        elif task['priority'] == 3:
            meta.append("🔽 Низкий приоритет")
        if meta:
            meta_label = tk.Label(content, text=" | ".join(meta), font=FONT_SMALL, bg=self.current_theme.TASK_BG, fg="#a0aec0")
            meta_label.pack(anchor='w', pady=(2, 0))

        btns = tk.Frame(content, bg=self.current_theme.TASK_BG)
        btns.pack(anchor='e', pady=(8, 0))

        # Современные кнопки действий
        toggle_btn = tk.Button(btns, text="✅" if not task['completed'] else "↩️",
                              command=lambda: self.toggle_task(task['id'], not task['completed']), 
                              relief="flat", bg=self.current_theme.SUCCESS_COLOR if not task['completed'] else self.current_theme.WARNING_COLOR,
                              fg="white", font=("Segoe UI", 10), cursor="hand2", bd=0,
                              activebackground="#00cc66" if not task['completed'] else "#cc8800")
        toggle_btn.pack(side='left', padx=3)
        
        color_btn = tk.Button(btns, text="🎨", command=lambda: self.change_color(task['id']), 
                             relief="flat", bg=self.current_theme.ACCENT_COLOR, fg="white", font=("Segoe UI", 10),
                             cursor="hand2", bd=0, activebackground="#0099cc")
        color_btn.pack(side='left', padx=3)
        
        if not task['completed']:
            pomodoro_btn = tk.Button(btns, text="🍅", command=lambda: self.pomodoro_mode(task), 
                                   relief="flat", bg=self.current_theme.WARNING_COLOR, fg="white", font=("Segoe UI", 10),
                                   cursor="hand2", bd=0, activebackground="#cc8800")
            pomodoro_btn.pack(side='left', padx=3)
            
        delete_btn = tk.Button(btns, text="🗑️", command=lambda: self.delete_task(task['id']), 
                              relief="flat", bg=self.current_theme.ERROR_COLOR, fg="white", font=("Segoe UI", 10),
                              cursor="hand2", bd=0, activebackground="#cc3333")
        delete_btn.pack(side='left', padx=3)

    def add_task_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("✨ Новая задача")
        dialog.geometry("420x400")
        dialog.configure(bg=self.current_theme.PRIMARY_BG)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Современный заголовок
        header_frame = tk.Frame(dialog, bg=self.current_theme.ACCENT_COLOR, height=50)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text="✨ Создать новую задачу", bg=self.current_theme.ACCENT_COLOR, fg="white",
                font=("Segoe UI", 16, "bold")).pack(pady=12)

        # Контент диалога
        content_frame = tk.Frame(dialog, bg=self.current_theme.PRIMARY_BG)
        content_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        tk.Label(content_frame, text="Заголовок:", bg=self.current_theme.PRIMARY_BG, fg=self.current_theme.TEXT_COLOR, font=FONT_TASK).pack(anchor='w', pady=(0, 5))
        title_entry = tk.Entry(content_frame, width=50, font=FONT_TASK, bg=self.current_theme.TASK_BG, fg=self.current_theme.TEXT_COLOR,
                              relief="flat", bd=0, insertbackground=self.current_theme.TEXT_COLOR)
        title_entry.pack(fill='x', pady=(0, 15))

        tk.Label(content_frame, text="Описание (необязательно):", bg=self.current_theme.PRIMARY_BG, fg=self.current_theme.TEXT_COLOR, font=FONT_TASK).pack(anchor='w', pady=(0, 5))
        desc_entry = tk.Text(content_frame, height=4, width=50, font=FONT_SMALL, bg=self.current_theme.TASK_BG, fg=self.current_theme.TEXT_COLOR,
                            relief="flat", bd=0, insertbackground=self.current_theme.TEXT_COLOR)
        desc_entry.pack(fill='x', pady=(0, 15))

        tk.Label(content_frame, text="Дедлайн (ГГГГ-ММ-ДД):", bg=self.current_theme.PRIMARY_BG, fg=self.current_theme.TEXT_COLOR, font=FONT_TASK).pack(anchor='w', pady=(0, 5))
        deadline_entry = tk.Entry(content_frame, width=20, font=FONT_TASK, bg=self.current_theme.TASK_BG, fg=self.current_theme.TEXT_COLOR,
                                 relief="flat", bd=0, insertbackground=self.current_theme.TEXT_COLOR)
        deadline_entry.pack(anchor='w', pady=(0, 15))

        tk.Label(content_frame, text="Приоритет:", bg=self.current_theme.PRIMARY_BG, fg=self.current_theme.TEXT_COLOR, font=FONT_TASK).pack(anchor='w', pady=(0, 5))
        priority_var = tk.IntVar(value=2)
        ttk.Radiobutton(content_frame, text="Высокий", variable=priority_var, value=1).pack(anchor='w', padx=20)
        ttk.Radiobutton(content_frame, text="Средний", variable=priority_var, value=2).pack(anchor='w', padx=20)
        ttk.Radiobutton(content_frame, text="Низкий", variable=priority_var, value=3).pack(anchor='w', padx=20)

        color_var = tk.StringVar(value=COLOR_PALETTE[0])
        tk.Label(content_frame, text="Цвет:", bg=self.current_theme.PRIMARY_BG, fg=self.current_theme.TEXT_COLOR, font=FONT_TASK).pack(anchor='w', pady=(10, 5))
        color_frame = tk.Frame(content_frame, bg=self.current_theme.PRIMARY_BG)
        color_frame.pack(anchor='w')
        for color in COLOR_PALETTE:
            btn = tk.Button(color_frame, bg=color, width=2, height=1, relief="flat",
                            command=lambda c=color: color_var.set(c))
            btn.pack(side='left', padx=2)

        def save():
            title = title_entry.get().strip()
            if not title:
                messagebox.showerror("Ошибка", "Заголовок обязателен!")
                return
            desc = desc_entry.get("1.0", "end-1c").strip()
            deadline = deadline_entry.get().strip()
            if deadline:
                try:
                    datetime.strptime(deadline, "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД.")
                    return
            else:
                deadline = None
            self.db.add_task(title, desc, color_var.get(), deadline, priority_var.get())
            dialog.destroy()
            self.load_tasks()
            self.update_motivation()

        # Кнопка сохранения
        save_btn = tk.Button(content_frame, text="💾 Сохранить", command=save, 
                           bg=self.current_theme.SUCCESS_COLOR, fg="white", relief="flat", font=FONT_BUTTON,
                           cursor="hand2", bd=0, activebackground="#00cc66", padx=30, pady=8)
        save_btn.pack(pady=20)

    def toggle_task(self, task_id, completed):
        self.db.toggle_task(task_id, completed)
        self.load_tasks()
        self.update_motivation()

    def delete_task(self, task_id):
        if messagebox.askyesno("Подтверждение", "Удалить задачу?"):
            self.db.delete_task(task_id)
            self.load_tasks()
            self.update_motivation()

    def change_color(self, task_id):
        color = colorchooser.askcolor()[1]
        if color:
            self.db.update_task_color(task_id, color)
            self.load_tasks()

    def ask_mood_once(self):
        if hasattr(self, '_mood_asked'):
            return
        self._mood_asked = True
        today_mood = self.db.get_today_mood()
        if not today_mood:
            self.show_mood_dialog()

    def show_mood_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Как ты себя чувствуешь?")
        dialog.geometry("300x220")
        dialog.configure(bg=self.current_theme.PRIMARY_BG)
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="Выбери настроение на сегодня:", bg=self.current_theme.PRIMARY_BG, fg=self.current_theme.TEXT_COLOR, font=FONT_TASK).pack(pady=10)

        moods = {
            "energetic": "⚡ Энергичный(ая)",
            "calm": "🧘 Спокойный(ая)",
            "happy": "😊 Радостный(ая)",
            "tired": "😴 Уставший(ая)",
            "stressed": "😰 Напряжённый(ая)"
        }

        mood_var = tk.StringVar(value="calm")

        for key, label in moods.items():
            tk.Radiobutton(dialog, text=label, variable=mood_var, value=key, bg=self.current_theme.PRIMARY_BG, fg=self.current_theme.TEXT_COLOR).pack(anchor='w', padx=30)

        def save_mood():
            self.db.log_mood(mood_var.get())
            self.update_motivation()
            dialog.destroy()

        tk.Button(dialog, text="Сохранить", command=save_mood, bg=self.current_theme.ACCENT_COLOR, fg="white").pack(pady=15)

    def update_motivation(self):
        tasks = self.db.get_tasks(only_active=True)
        count = len(tasks)
        mood = self.db.get_today_mood() or "calm"

        mood_quotes = {
            "energetic": [
                "Ты заряжен(а)! Давай покорим список задач! ⚡",
                "Энергия бьёт ключом — используй её с умом!"
            ],
            "calm": [
                "Спокойствие — твоя суперсила. Делай шаг за шагом.",
                "Ты в потоке. Продолжай в том же духе."
            ],
            "happy": [
                "Улыбка + продуктивность = идеальный день! 😊",
                "Счастье — лучший мотиватор. Используй его!"
            ],
            "tired": [
                "Даже маленький шаг — это прогресс. Отдохни после.",
                "Ты устал(а), но всё равно идёшь вперёд. Респект."
            ],
            "stressed": [
                "Сделай глубокий вдох. Начни с самой маленькой задачи.",
                "Ты не один(одна). Раздели задачу на части — и всё получится."
            ]
        }

        if count == 0:
            tip = "Всё сделано! Ты — легенда. 🏆"
        else:
            tip = random.choice(mood_quotes.get(mood, mood_quotes["calm"]))

        self.motivation_label.config(text=f"💡 {tip}")

    def update_profile_display(self):
        profile = self.db.get_profile()
        self.profile_label.config(text=f"{profile['level']} | {profile['total_points']} очков")

    def pomodoro_mode(self, task):
        dialog = tk.Toplevel(self.root)
        dialog.title("🍅 Pomodoro Timer")
        dialog.geometry("420x350")
        dialog.configure(bg=self.current_theme.PRIMARY_BG)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Современный заголовок
        header_frame = tk.Frame(dialog, bg=self.current_theme.WARNING_COLOR, height=50)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text="🍅 Pomodoro Timer", bg=self.current_theme.WARNING_COLOR, fg="white",
                font=("Segoe UI", 16, "bold")).pack(pady=12)

        self.pomodoro_running = False
        self.pomodoro_seconds = 25 * 60
        session_count = self.db.get_pomodoro_count(task['id'])
        self.session_num = (session_count % 4) + 1

        timer_label = tk.Label(dialog, text="25:00", font=("Segoe UI", 32, "bold"), bg=self.current_theme.PRIMARY_BG, fg=self.current_theme.ACCENT_COLOR)
        timer_label.pack(pady=20)

        status_label = tk.Label(dialog, text=f"Сессия {self.session_num} из 4", bg=self.current_theme.PRIMARY_BG, fg=self.current_theme.TEXT_COLOR)
        status_label.pack()

        progress = ttk.Progressbar(dialog, orient="horizontal", length=300, mode="determinate")
        progress.pack(pady=10)
        progress["maximum"] = 25 * 60

        def update_timer():
            if self.pomodoro_running and self.pomodoro_seconds > 0:
                mins, secs = divmod(self.pomodoro_seconds, 60)
                timer_label.config(text=f"{mins:02d}:{secs:02d}")
                progress["value"] = 25 * 60 - self.pomodoro_seconds
                self.pomodoro_seconds -= 1
                self.pomodoro_timer_id = dialog.after(1000, update_timer)
            else:
                self.pomodoro_running = False
                if self.pomodoro_seconds <= 0:
                    self.db.add_pomodoro_session(task['id'], self.session_num)
                    self.update_profile_display()
                    messagebox.showinfo("🍅 Pomodoro", "Время вышло! Сделай 5-минутный перерыв.")
                    dialog.destroy()
                    self.load_tasks()
                    self.update_motivation()

        def start_pause():
            if not self.pomodoro_running:
                self.pomodoro_running = True
                btn_text.set("⏸️ Пауза")
                update_timer()
            else:
                self.pomodoro_running = False
                btn_text.set("▶️ Продолжить")
                if self.pomodoro_timer_id:
                    dialog.after_cancel(self.pomodoro_timer_id)

        def on_close():
            if self.pomodoro_timer_id:
                dialog.after_cancel(self.pomodoro_timer_id)
            dialog.destroy()

        dialog.protocol("WM_DELETE_WINDOW", on_close)

        # Кнопки управления
        btn_frame = tk.Frame(dialog, bg=self.current_theme.PRIMARY_BG)
        btn_frame.pack(pady=20)
        
        btn_text = tk.StringVar(value="▶️ Старт")
        start_btn = tk.Button(btn_frame, textvariable=btn_text, command=start_pause, 
                            bg=self.current_theme.SUCCESS_COLOR, fg="white", font=FONT_BUTTON, relief="flat",
                            cursor="hand2", bd=0, activebackground="#00cc66", padx=20, pady=8)
        start_btn.pack(side='left', padx=10)
        
        cancel_btn = tk.Button(btn_frame, text="❌ Отмена", command=on_close, 
                             bg=self.current_theme.ERROR_COLOR, fg="white", font=FONT_BUTTON, relief="flat",
                             cursor="hand2", bd=0, activebackground="#cc3333", padx=20, pady=8)
        cancel_btn.pack(side='left', padx=10)

    def show_stats(self):
        stats = self.db.get_weekly_stats()
        profile = self.db.get_profile()
        dialog = tk.Toplevel(self.root)
        dialog.title("📊 Статистика за неделю")
        dialog.geometry("450x400")
        dialog.configure(bg=self.current_theme.PRIMARY_BG)
        
        # Современный заголовок
        header_frame = tk.Frame(dialog, bg=self.current_theme.SUCCESS_COLOR, height=50)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text="📊 Статистика", bg=self.current_theme.SUCCESS_COLOR, fg="white",
                font=("Segoe UI", 16, "bold")).pack(pady=12)

        tk.Label(dialog, text="📈 Задач выполнено за последние 7 дней:", font=FONT_TITLE, bg=self.current_theme.PRIMARY_BG).pack(pady=10)

        if not stats:
            tk.Label(dialog, text="Нет данных", bg=self.current_theme.PRIMARY_BG).pack()
        else:
            total = sum(s['completed_count'] for s in stats)
            tk.Label(dialog, text=f"Всего: {total}", font=("Segoe UI", 14, "bold"), bg=self.current_theme.PRIMARY_BG).pack(pady=5)
            for s in stats:
                tk.Label(dialog, text=f"{s['date']}: {s['completed_count']} задач", bg=self.current_theme.PRIMARY_BG).pack()

        tk.Label(dialog, text=f"\n🏆 Уровень: {profile['level']}", font=("Segoe UI", 12, "bold"), bg=self.current_theme.PRIMARY_BG).pack(
            pady=5)
        next_level = 100 if profile['total_points'] < 100 else (300 if profile['total_points'] < 300 else 500)
        tk.Label(dialog, text=f"Очки: {profile['total_points']}/{next_level} до следующего уровня",
                 bg=self.current_theme.PRIMARY_BG).pack()


if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()