#!/usr/bin/env python3
"""
Voice Command Controller
Удерживай Cmd и произнеси команду — скрипт её выполнит.
"""
import speech_recognition as sr
import subprocess
import time
import threading
from pynput import keyboard as pynput_keyboard

# ── Состояние ──────────────────────────────────────────────────────────────

recording_lock = threading.Lock()
recording_active = False

recognizer = sr.Recognizer()
microphone = sr.Microphone()

recognizer.energy_threshold = 100
recognizer.dynamic_energy_threshold = True
recognizer.pause_threshold = 1.0
recognizer.phrase_threshold = 0.01
recognizer.non_speaking_duration = 0.5

# ══════════════════════════════════════════════════════════════════════════
#  КОМАНДЫ
#  Чтобы добавить новую команду:
#  1. Напиши функцию-обработчик def handle_xxx(query): ...
#  2. Добавь запись в COMMANDS = [ { "triggers": [...], "handler": handle_xxx } ]
#
#  query — это часть фразы после ключевого слова (может быть пустой строкой)
# ══════════════════════════════════════════════════════════════════════════

def handle_opencode(query: str):
    """Открыть opencode, опционально с вопросом."""
    print("Открываю opencode...")
    cmd = f'opencode run "{query}"' if query else "opencode"
    subprocess.run(
        ["osascript", "-e", f'tell app "Terminal" to do script "{cmd}"'],
        check=False
    )

def handle_calibrate(query: str):
    """Перекалибровать порог микрофона."""
    print("Калибровка микрофона (5 сек тишины)...")
    with microphone as source:
        recognizer.adjust_for_ambient_noise(source, duration=5)
    print(f"Готово! Порог энергии: {recognizer.energy_threshold}")

def handle_exit(query: str):
    """Завершить скрипт."""
    print("До свидания!")
    raise SystemExit(0)

# ── Реестр команд ──────────────────────────────────────────────────────────
#
#  triggers  — список фраз, любая из которых активирует команду (lowercase)
#  handler   — функция(query: str) которая выполняет команду
#  strip_trigger — если True, из распознанной фразы вырезается триггер
#                  и остаток передаётся в handler как query
#
COMMANDS = [
    {
        "triggers": ["open opencode", "запусти opencode", "открой opencode",
                     "opencode", "open код", "запусти код","открой open source","открой open sou"],
        "handler": handle_opencode,
        "strip_trigger": True,
    },
    {
        "triggers": ["калибровка", "calibrate"],
        "handler": handle_calibrate,
        "strip_trigger": False,
    },
    {
        "triggers": ["выход", "exit", "bye", "пока"],
        "handler": handle_exit,
        "strip_trigger": False,
    },
]

# ══════════════════════════════════════════════════════════════════════════

def match_command(text: str):
    """Ищет первую подходящую команду. Возвращает (handler, query) или None."""
    text = text.lower().strip()
    for cmd in COMMANDS:
        for trigger in cmd["triggers"]:
            if trigger in text:
                query = text.replace(trigger, "").strip() if cmd["strip_trigger"] else ""
                return cmd["handler"], query
    return None, None

def listen(timeout=10) -> str:
    with microphone as source:
        print("🎤 Слушаю...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=timeout)
        except sr.WaitTimeoutError:
            print("Таймаут — ничего не услышал")
            return ""
    try:
        text = recognizer.recognize_google(audio, language="ru-RU")
        print(f"Распознано: {text}")
        return text.lower().strip()
    except sr.UnknownValueError:
        print("Не удалось распознать речь")
        return ""
    except sr.RequestError as e:
        print(f"Ошибка сервиса: {e}")
        return ""

# ── Клавиатурный listener ──────────────────────────────────────────────────

def on_press(key):
    global recording_active
    if key == pynput_keyboard.Key.cmd:
        with recording_lock:
            if not recording_active:
                recording_active = True
                print("[🔴 Запись...]")

def on_release(key):
    global recording_active
    if key == pynput_keyboard.Key.cmd:
        with recording_lock:
            recording_active = False
        print("[⬛ Ожидание...]")

def start_keyboard_listener():
    listener = pynput_keyboard.Listener(on_press=on_press, on_release=on_release)
    listener.daemon = True
    listener.start()

# ── Главный цикл ───────────────────────────────────────────────────────────

def main():
    global recording_active

    print("=== Voice Command Controller ===")
    print("Удерживай Cmd и произнеси команду.")
    print(f"Доступно команд: {len(COMMANDS)}")
    print()

    start_keyboard_listener()

    while True:
        with recording_lock:
            is_recording = recording_active

        if is_recording:
            text = listen()
            with recording_lock:
                recording_active = False

            if text:
                handler, query = match_command(text)
                if handler:
                    handler(query)
                else:
                    print(f"Неизвестная команда: «{text}»")
        else:
            time.sleep(0.05)

if __name__ == "__main__":
    main()