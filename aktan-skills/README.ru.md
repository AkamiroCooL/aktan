# AKTAN Director 2.0

21 навык AKTAN. Director подбирает инструкции по задаче. Семь новых направлений приведены ниже. [Superpowers](https://github.com/obra/superpowers) подключается отдельно и не требует Loore. [Версия и 15 имён](superpowers.lock.json).

> $aktan-director Сравни сохранения в Reels.csv за одинаковый срок. Предложи две идеи для шефа, дай первые кадры и проверь расчёты. Без публикации.

[Шаблон CSV](skills/aktan-analytics/template.csv) · Один аккаунт и формат на файл. Запуск из этой папки — `python skills/aktan-analytics/scripts/reels.py Reels.csv`. Статус продвижения пиши одинаково. Память хранится локально в ~/.codex/aktan-memory по запросу.

Для обновления старой версии сначала сохрани папку aktan-director за пределами skills и сравни изменения. Установщик не заменяет изменённые файлы. Старое видео установки показывает 14 навыков.

| Skill | Назначение |
|---|---|
| [aktan-memory](skills/aktan-memory/SKILL.md) | Память проекта |
| [aktan-research](skills/aktan-research/SKILL.md) | Исследование |
| [aktan-analytics](skills/aktan-analytics/SKILL.md) | Аналитика |
| [aktan-trends](skills/aktan-trends/SKILL.md) | Тренды |
| [aktan-workflow](skills/aktan-workflow/SKILL.md) | План работы |
| [aktan-quality-control](skills/aktan-quality-control/SKILL.md) | Контроль качества |
| [aktan-business](skills/aktan-business/SKILL.md) | Работа с брендами |

Для подключения Superpowers через skill-installer используй эту команду из папки aktan-skills в PowerShell. Пропусти шаг при наличии плагина.
```powershell
$lock = Get-Content superpowers.lock.json -Raw | ConvertFrom-Json
$paths = $lock.skills | ForEach-Object { "skills/$_" }
python "$HOME/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py" --repo $lock.repository --ref $lock.commit --path $paths
```

[English](README.md) · [Примеры до и после](examples.md) · [Как помочь](CONTRIBUTING.md) · [Лицензия MIT для этой папки](LICENSE)

### Быстрая установка

Из папки `aktan-skills` выполни команды с Python 3.9 или новее.

```sh
python install.py --dry-run
python install.py
python install.py --check
```

Если установленная версия отличается, установщик остановится до копирования. Сохрани свои изменения отдельно. Для теста в пустой папке добавь ко всем командам `--dest ./sandbox`.

[Демо установки](media/install.mp4) · [Монтаж первых восьми секунд](media/edit.mp4)

21 навык Codex для разработки и монтажа видео. Начни с [aktan-director](skills/aktan-director/SKILL.md). Он выбирает нужные инструкции по задаче и материалам.

> $aktan-director Подготовь из одной съёмки шефа англоязычный Short на 20 секунд и Reels про закулисье. Дай два разных начала и список общих кадров.

| Задача | Навык |
|---|---|
| Аудитория, двухнедельный пилот и аналитика | aktan-audience |
| Сценарий и первые секунды | aktan-story, aktan-reels-hook |
| Монтаж и объясняющая графика | aktan-retention |
| Свет, материалы и цвет | aktan-cinematic-realism |
| Исторические гипотезы и игровые истории | aktan-history, aktan-roblox |
| Кулинарные ролики и выпуски | food-shorts, food-longform |
| Съёмка, звук и переходы на кухне | food-picture, food-sound, food-transitions |
| Проверка и публикация | youtube-publish |

## Установка

Скопируй нужные папки из `skills/` в `~/.codex/skills/`. Перед заменой одноимённых папок сравни версии. В новом чате вызови `$aktan-director`. Дополнительные плагины для работы с видео и аналитикой устанавливаются отдельно.

## Проверка перед загрузкой

Для локальной проверки нужны Python 3 и ffprobe. Создай JSON рядом с видео по [образцу](skills/youtube-publish/metadata.example.json). Проверь видимость и параметры аудитории.

```sh
python skills/youtube-publish/scripts/publish.py --video video.mp4 --dry-run
```

Этот режим проверяет файл без загрузки. Для API см. [настройку](skills/youtube-publish/SETUP.md). Храни OAuth-файлы и ключи вне Git. Telegram по умолчанию отключён.

Состав версии — семь адаптаций по материалам ChatGPT, шесть перенесённых навыков Claude плюс Director и семь новых навыков. Синхронизация с облачными версиями не выполняется.
