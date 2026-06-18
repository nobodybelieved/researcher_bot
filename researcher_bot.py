# -*- coding: utf-8 -*-

import sys
import json
from pathlib import Path
from datetime import date


OUTPUT_DIR = Path(r"C:\Users\rahym\Documents\Obsidian Vault\Resources\Researcher bot\finance history")

SCRIPT_DIR = Path(__file__).parent
ROADMAP_FILE = SCRIPT_DIR / "roadmap.json"
PROGRESS_FILE = SCRIPT_DIR / "progress.json"

DEFAULT_ROADMAP = [
    {"era": "1602", "title": "Рождение Амстердамской биржи и Ост-Индская компания"},
    {"era": "1609", "title": "Банк Амстердама и первая короткая продажа (Исаак ле Мэр)"},
    {"era": "1637", "title": "Тюльпаномания"},
    {"era": "1688", "title": "Confusion de Confusiones — первая книга о биржевой торговле"},
    {"era": "1694", "title": "Основание Банка Англии"},
    {"era": "1711-1720", "title": "Пузырь Южных морей"},
    {"era": "1720", "title": "Пузырь Миссисипи и Джон Ло (Франция)"},
    {"era": "1792", "title": "Соглашение под платаном — рождение Нью-Йоркской биржи"},
    {"era": "1815", "title": "Ротшильды и Ватерлоо — преимущество информации"},
    {"era": "1819", "title": "Паника 1819 года — первый крупный кризис в США"},
    {"era": "1857", "title": "Паника 1857 года"},
    {"era": "1869", "title": "Чёрная пятница — золотая паника"},
    {"era": "1907", "title": "Паника 1907 года и роль Дж. П. Моргана"},
    {"era": "1913", "title": "Создание Федеральной резервной системы"},
    {"era": "1929", "title": "Крах Уолл-стрит и Великая депрессия"},
    {"era": "1933", "title": "Закон Гласса-Стиголла"},
    {"era": "1944", "title": "Бреттон-Вудская система"},
    {"era": "1971", "title": "Никсон отменяет золотой стандарт"},
    {"era": "1987", "title": "Чёрный понедельник"},
    {"era": "2000", "title": "Пузырь доткомов"},
    {"era": "2008", "title": "Мировой финансовый кризис"},
    {"era": "2010", "title": "Flash Crash"},
    {"era": "2020", "title": "Обвал из-за COVID-19"},
    {"era": "2021", "title": "GameStop и мем-акции"},
]


def load_roadmap():
    if not ROADMAP_FILE.exists():
        try:
            ROADMAP_FILE.write_text(
                json.dumps(DEFAULT_ROADMAP, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            print("Создан файл roadmap.json со стартовым списком тем.")
        except OSError as e:
            print("Не удалось создать roadmap.json:", e)
            sys.exit(1)
        return DEFAULT_ROADMAP

    try:
        return json.loads(ROADMAP_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print("Не удалось прочитать roadmap.json (проверь, что внутри корректный JSON):", e)
        sys.exit(1)


def load_progress():
    if not PROGRESS_FILE.exists():
        return {"current_index": 0, "day_counter": 0, "last_run_date": "", "last_file": ""}

    try:
        return json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print("Не удалось прочитать progress.json:", e)
        sys.exit(1)


def save_progress(progress):
    try:
        PROGRESS_FILE.write_text(
            json.dumps(progress, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError as e:
        print("Не удалось сохранить progress.json:", e)
        sys.exit(1)


def clean_filename(name):
    bad_chars = '\\/:*?"<>|'
    for ch in bad_chars:
        name = name.replace(ch, "")
    return name


def build_note(era, title, today, day_counter):
    """Собрать текст заметки по шаблону, подставив значения."""
    # Бриф внутри ``` — это код-блок Markdown, его удобно копировать одним куском.
    note = f"""---
era: "{era}"
created: "{today}"
day: {day_counter}
---

# {era} — {title}

> [!note] Как пользоваться
> 1. Скопируй блок БРИФ ниже целиком и вставь в чат с Claude.
> 2. Вставь ответ Claude в раздел РАЗБОР.
> 3. Перепроверь хотя бы один факт по авторитетному источнику.

## 📋 БРИФ (скопировать в чат)

```
Ты — мой ресёрчер по истории финансов. Сделай разбор темы:
«{era} — {title}».

Формат строго по разделам:
- Что произошло
- Почему так произошло (контекст, причины)
- К чему это привело (последствия)
- Закономерность (повторяющийся механизм, если он тут есть)
- Где это повторилось (более позднее событие по той же закономерности; чем похоже, чем отличается)
- 2 интересных факта (только сфера: финансы, торговля, капитал, рынок)
- Источники (ссылки на проверяемые источники)

Правила:
- Каждое фактическое утверждение подкрепи источником в разделе «Источники».
- Если не уверен в факте (дата, имя, цифра) — напиши «не подтверждено», НЕ выдумывай.
```

## 📖 РАЗБОР
(сюда вставить ответ Claude)

### Что произошло

### Почему так произошло

### К чему это привело

### Закономерность

### Где это повторилось

### 2 факта

### Источники
"""
    return note


def main():
    force = "--force" in sys.argv

    today = date.today().isoformat()

    roadmap = load_roadmap()
    progress = load_progress()

    if not force and progress.get("last_run_date") == today:
        print("Заметка на сегодня уже создана:", progress.get("last_file", ""))
        return

    index = progress.get("current_index", 0)
    if index >= len(roadmap):
        print("Роадмап пройден. Добавь новые темы в roadmap.json")
        return

    topic = roadmap[index]
    era = topic["era"]
    title = topic["title"]

    day_counter = progress.get("day_counter", 0) + 1
    raw_name = f"Day {day_counter:02d} — {era} {title}.md"
    filename = clean_filename(raw_name)

    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        print("Не удалось создать папку для заметок:", e)
        print("Проверь путь OUTPUT_DIR в начале скрипта.")
        return

    note_path = OUTPUT_DIR / filename

    if note_path.exists():
        print("Файл уже существует, не перезаписываю:", note_path)
        return

    note_text = build_note(era, title, today, day_counter)
    try:
        note_path.write_text(note_text, encoding="utf-8")
    except OSError as e:
        print("Не удалось записать заметку:", e)
        return

    progress["current_index"] = index + 1
    progress["day_counter"] = day_counter
    progress["last_run_date"] = today
    progress["last_file"] = str(note_path)
    save_progress(progress)

    print(f"Готово. Создана заметка: {note_path}. Тема: {era} — {title}")
    print("Открой файл, скопируй блок БРИФ в чат с Claude, вставь ответ в заметку.")


if __name__ == "__main__":
    main()
