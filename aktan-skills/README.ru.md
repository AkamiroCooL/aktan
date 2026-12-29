# AKTAN Skills

[LUNA / Nocturne](demos/luna-cinematic/README.md) · Две версии одного пролёта и редактируемая сцена, доработанная через Blender MCP.

[LUNA — ночная прачечная](demos/luna/README.md) · Пятисекундный пролёт камеры, редактируемая сцена Blender и скрипты сборки.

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

14 навыков Codex для разработки и монтажа видео. Начни с [aktan-director](skills/aktan-director/SKILL.md). Он выбирает нужные инструкции по задаче и материалам.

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

Состав версии — семь адаптаций по материалам ChatGPT, шесть перенесённых навыков Claude и новый директор. Синхронизация с облачными версиями не выполняется.
