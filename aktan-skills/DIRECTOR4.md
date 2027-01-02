# AKTAN Director 4.0

В комплекте 37 навыков с префиксом aktan- и шесть навыков для еды и YouTube. Grill Me и пять сторонних инструментов устанавливаются отдельно. Для локального режима не нужны ключи API или подписки.

## Adobe After Effects

[Локальный MCP для Windows](after-effects/README.md) подключается отдельно. Director передаёт импорт, монтаж, эффекты, сохранение AEP и проверку рендера MP4 в aktan-motion-design. При обновлении сохраните обе предыдущие папки aktan-director и aktan-motion-design вне skills.

## Grill Me

[Grill Me от Matt Pocock](https://github.com/mattpocock/skills/tree/558baad362af1352fb24c7998d758ba15ed8d581/skills/productivity/grill-me) подключается вместе с grilling. Для установки только этой пары после обновления Director выполните из aktan-skills команду `py -3.12 tools_v4.py --grill-only`. Полная установка tools_v4.py уже включает оба навыка. При обновлении предыдущей версии сохраните старую папку aktan-director вне skills, затем выполните install.py и install.py --check.

> $aktan-director Grill Me. Проверь идею продолжения сериала через вопросы. Сначала сверь прошлые серии. Остановись на брифе.

Director обращается к grilling. Явный вызов $grill-me сохранён. В первом раунде ожидаются вопросы только о нерешённых вариантах с рекомендациями. Рендер до согласования не запускается. Запрос «Сделай монтаж по утверждённому плану» пропускает интервью.

## Маршруты

| Задача | Новый навык | С чем работает |
| --- | --- | --- |
| Проверить предыдущие серии | aktan-series-memory | Локальный журнал, aktan-story |
| Поставить шутку | aktan-meme-director | aktan-roblox, aktan-retention |
| Проверить популярность по региону и дате | aktan-meme-trends | aktan-trends, доступные публичные источники |
| Сделать мем из кадра | aktan-meme-visual | [Meme Maker](https://github.com/xevrion/claude-skill-meme-making) |
| Выбрать паузу и кадр реакции | aktan-comedy-timing | aktan-shot-list |
| Найти эффект и совместить с кадром | aktan-meme-sounds | [Meme Sounds](https://github.com/TravnikovDev/claude-meme-sounds-skill), [FUN SFX](https://github.com/bryllim/fun-sfx), aktan-roblox-sfx |
| Найти зависимости в Python | aktan-knowledge-graph | [Graphify](https://github.com/Graphify-Labs/graphify), локальный AST |
| Упростить изменение кода | aktan-code-efficiency | [Ponytail](https://github.com/DietrichGebert/ponytail), инструкции lite для текущей задачи |

Пример запроса для Codex

> $aktan-director Проверь журнал сериала и предложи шутку для следующей серии. Сделай мем из предоставленного кадра. На копии видео совмести звук камеры с реакцией на 0,8 с. Проверь результат без публикации.

## Установка в Windows

Запускайте из aktan-skills. Нужны Python 3.12, FFmpeg и ffprobe в PATH. Если проверка сообщает о конфликте, сравните версии и сохраните изменённую папку навыка за пределами каталога skills перед заменой. Установщики не затирают отличающиеся файлы.

~~~powershell
py -3.12 install.py --dry-run
py -3.12 install.py
py -3.12 install.py --check
$envDir = "$HOME/Documents/Codex/AKTAN4/runtime"
py -3.12 -m venv $envDir
$py = "$envDir/Scripts/python.exe"
& $py -m pip install Pillow numpy PyYAML "https://github.com/Graphify-Labs/graphify/archive/6f8b2d1da28a9b53b7282ea2bfdaa90f1032f770.zip"
& $py -B tools_v4.py
& $py -B -m unittest
$skills = "$HOME/.codex/skills"
& $py -B "$skills/aktan-meme-sounds/scripts/catalog.py" camera
& $py -B "$skills/aktan-knowledge-graph/scripts/graph.py" ./skills ./graph-local.json
~~~

Для нестандартного CODEX_HOME измените $skills. При другом пути к Python задайте AKTAN_PYTHON для Director. Не публикуйте локальный граф без проверки путей. Для полного удаления добавлений уберите только установленные этим обновлением каталоги и восстановите сохранённую версию Director.

## Аудио и сторонние материалы

tools-v4.lock.json фиксирует коммиты и SHA-256 выбранных файлов. tools_v4.py добавляет локальные инструкции, ограничивает запуск Ponytail и не загружает каталоги аудио целиком. Лицензии сторонних проектов сохраняют свои условия. MIT проекта не распространяется на чужие звуки.

В поиске 71 запись FUN SFX, 56 записей Meme Sounds и четыре отдельных эффекта. При чистой установке доступны 28 + 4 файла. Поле verified_file содержит путь только после сверки хеша. Остальные записи служат для поиска. Это не рейтинг США. Полная проверка upstream FUN SFX ожидает все 71 файл. Перед публикацией проверьте права на конкретный эффект или замените его своим.

Для своего файла сначала измерьте момент удара через meme-sounds/scripts/hit.py. Если удар на 0,27 с, а реакция в видео на 0,80 с, передайте cue.py аргументы input.mp4 --cue fx.wav@0.80:0.27 --gain -10 --out new.mp4. Используйте новый путь для результата.
