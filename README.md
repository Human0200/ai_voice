
# Voice Command Controller

Удерживай **Cmd** и произнеси команду — скрипт её выполнит.

## Установка

```bash
pip install SpeechRecognition pynput pyaudio
```

> macOS: дай терминалу доступ в
>
> **Системные настройки → Конфиденциальность → Универсальный доступ**

## Запуск

```bash
python voice_gemini.py
```

---

## Как добавить команду

Всё находится в одном файле, секция  **КОМАНДЫ** .

### Шаг 1 — написать обработчик

```python
def handle_browser(query: str):
    """Открыть браузер, опционально с поисковым запросом."""
    url = f"https://google.com/search?q={query}" if query else "https://google.com"
    subprocess.run(["open", url], check=False)
```

`query` — часть фразы **после** ключевого слова.

Например, фраза *«открой браузер котики»* → `query = "котики"`.

Если `strip_trigger: False` — `query` всегда пустая строка.

### Шаг 2 — зарегистрировать в COMMANDS

```python
COMMANDS = [
    ...
    {
        "triggers": ["открой браузер", "open browser", "браузер"],
        "handler": handle_browser,
        "strip_trigger": True,   # вырезать триггер и передать остаток в query
    },
]
```

| Поле          | Тип        | Описание                                                                                                                  |
| ----------------- | ------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| `triggers`      | `list[str]` | Фразы-активаторы (lowercase). Достаточно чтобы фраза**содержала**триггер |
| `handler`       | `func(str)` | Функция-обработчик                                                                                               |
| `strip_trigger` | `bool`      | `True`— передать хвост фразы в `query`;`False`—`query`будет `""`                              |

### Примеры команд

```python
# Открыть файл
def handle_open_file(query: str):
    subprocess.run(["open", query], check=False)
# trigger: "открой файл", strip_trigger: True
# → "открой файл ~/Desktop/notes.txt"  →  query = "~/Desktop/notes.txt"

# Сделать скриншот
def handle_screenshot(query: str):
    subprocess.run(["screencapture", "-i", "~/Desktop/screenshot.png"], check=False)
# trigger: "скриншот", strip_trigger: False

# Напомнить через N минут
def handle_reminder(query: str):
    # query = "через 5 минут позвонить маме"
    subprocess.run(["osascript", "-e",
        f'display notification "{query}" with title "Напоминание"'], check=False)
# trigger: "напомни", strip_trigger: True
```

---

## Архитектура

```
main()
 ├── start_keyboard_listener()   # pynput: Cmd down/up → recording_active
 └── loop
      ├── [Cmd held]  listen()         # запись и распознавание через Google
      │               match_command()  # поиск триггера в COMMANDS
      │               handler(query)   # выполнение
      └── [idle]      sleep(0.05)      # не грузим CPU
```

**Добавление новой команды не требует изменений** в `main()`, `listen()` или `match_command()` — только новая функция + запись в `COMMANDS`.
