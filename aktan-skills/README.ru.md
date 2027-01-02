# AKTAN Director 4.0

[Новые навыки, Grill Me, пять инструментов и установка](DIRECTOR4.md) · [After Effects MCP](after-effects/README.md)

43 навыка AKTAN. Director подбирает инструкции по задаче. Включает навыки версии 2.0. [Superpowers](https://github.com/obra/superpowers) подключается отдельно и не требует Loore. [Версия и 15 имён](superpowers.lock.json).

> $aktan-director Сравни сохранения в Reels.csv за одинаковый срок. Предложи две идеи для шефа, дай первые кадры и проверь расчёты. Без публикации.

[Шаблон CSV](skills/aktan-analytics/template.csv) · Один аккаунт и формат на файл. Запуск из этой папки — `python skills/aktan-analytics/scripts/reels.py Reels.csv`. Статус продвижения пиши одинаково. Память хранится локально в ~/.codex/aktan-memory по запросу.

Для обновления старой версии сначала сохрани папки aktan-director и aktan-motion-design за пределами skills и сравни изменения. Установщик не заменяет изменённые файлы. Старое видео установки показывает 14 навыков.

## Cinematic Studio

13 новых навыков. [Локальное подключение Open Generative AI](STUDIO.md). Приложение, модель и движок устанавливаются отдельно.

> $aktan-director Подготовь 12-секундный ролик с оригинальным роботом на кухне. Дай три плана с оптикой, светом и движением. 24 fps, без облака.

| Задача | Навык |
|---|---|
| [Варианты идеи](skills/aktan-viral-ideas/SKILL.md) | aktan-viral-ideas |
| [Постановка кадра](skills/aktan-image-director/SKILL.md) | aktan-image-director |
| [Серия изображений](skills/aktan-image-blocks/SKILL.md) | aktan-image-blocks |
| [Раскадровка](skills/aktan-shot-list/SKILL.md) | aktan-shot-list |
| [Единство стиля](skills/aktan-style-lock/SKILL.md) | aktan-style-lock |
| [Камера и оптика](skills/aktan-camera/SKILL.md) | aktan-camera |
| [Черновая 3D-сцена](skills/aktan-3d-previs/SKILL.md) | aktan-3d-previs |
| [Моушн-дизайн](skills/aktan-motion-design/SKILL.md) | aktan-motion-design |
| [Цветокоррекция](skills/aktan-cinematic-grade/SKILL.md) | aktan-cinematic-grade |
| [Сообщество](skills/aktan-community/SKILL.md) | aktan-community |
| [Локальная AI-студия](skills/aktan-ai-studio/SKILL.md) | aktan-ai-studio |
| [Анимация персонажей](skills/aktan-character-animation/SKILL.md) | aktan-character-animation |
| [Объяснение в 3D](skills/aktan-3d-explainer/SKILL.md) | aktan-3d-explainer |

## Director 2.x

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

43 навыка Codex для разработки и монтажа видео. Начни с [aktan-director](skills/aktan-director/SKILL.md). Он выбирает нужные инструкции по задаче и материалам.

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

Состав версии — семь адаптаций по материалам ChatGPT, шесть перенесённых навыков Claude плюс Director и двадцать дополнительных навыков. Синхронизация с облачными версиями не выполняется.

## AKTAN Studio MCP · RTX 4050

[Local MCP · 6 backends / 11 tools](local-studio/README.md) · [Lava Run · 15 s · MP4 + source](demos/skyrun/README.md)
