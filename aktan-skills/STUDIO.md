# AKTAN Director 3.0 · Open Generative AI

Связь с [Open Generative AI Desktop 2.1.0](https://github.com/Anil-matcha/Open-Generative-AI/releases/tag/v2.1.0) работает на Windows x64 через общую модель и движок sd.cpp. Скрипт передаёт приложению [папку данных](https://github.com/Anil-matcha/Open-Generative-AI/blob/v2.1.0/electron/lib/localInferencePaths.js) и [путь к sd-cli](https://github.com/Anil-matcha/Open-Generative-AI/blob/v2.1.0/electron/lib/localInference.js) только для запускаемого процесса. Рендер вызывает этот же движок напрямую. Внутренний интерфейс программы, её история и облачные студии не автоматизированы. Подписки и ключи для локального рендера не требуются.

## Настройка на другом компьютере

Код навыков хранится отдельно от приложения, DLL и весов. У каждого компонента собственные условия использования. Прочитай их перед установкой. В качестве корня используется ~/Documents/Codex/AKTAN-Studio. Для другого пути задай AKTAN_STUDIO_HOME. В корне нужны следующие файлы.

1. В app размести содержимое Windows x64 сборки из релиза выше, включая Open Generative AI.exe и resources/app.asar. Можно скопировать установленную папку или извлечь её через 7-Zip. SHA-256 файла Setup 2.1.0.exe равен 35011e3dfdb4040b91d4c1b6745c62f231c1486de48c2a6692477fcb398eede4. У сборки нет подписи Authenticode.
2. В data/bin распакуй [sd.cpp Vulkan x64](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1352-400a530) вместе с DLL. SHA-256 архива sd-master-400a530-bin-win-vulkan-x64.zip равен 8deed846e8ca3d3aff009f64bbde37b23719b9484e8fd091382640bfecce694a.
3. В data/models помести [DreamShaper_8_pruned.safetensors](https://huggingface.co/Lykon/DreamShaper/blob/main/DreamShaper_8_pruned.safetensors). Это профиль для изображений. Модели видео, речи и синхронизации губ в комплект не входят.

## Команды

Из каталога aktan-skills с Python 3.9+ выполни проверку. Для другой версии приложения сверяй новые контрольные суммы с источником отдельно. Проверка охватывает файлы из CHECKS в скрипте и не заменяет проверку всей сборки.

```powershell
$bridge = "skills/aktan-ai-studio/scripts/studio.py"
python $bridge status --verify
python $bridge render --prompt "A blue ceramic bowl on a wooden table, soft morning light" --output bowl.png --seed 17
python $bridge open
```

Для установленного навыка скрипт находится в ~/.codex/skills/aktan-ai-studio/scripts/studio.py. При открытии студии пропусти ввод ключа, выбери Local Models и DreamShaper. Если приложение уже работает со старой папкой, заверши его после сохранения своих проектов и запусти через open. Локальная генерация не требует подключения к API. Само настольное приложение может обращаться в сеть, например за каталогом.

## Пример задачи

> $aktan-director Подготовь три плана для 12-секундного объяснения на кухне. Сохрани форму синей миски и направление света. Сделай локальный тестовый кадр через aktan-ai-studio. Укажи, какие детали ещё нужно проверить в Blender. Не используй платные сервисы.

## English

Windows x64 local image profile. Store the pinned desktop app in app/, Vulkan binaries in data/bin/ and DreamShaper 8 weights in data/models/ under AKTAN_STUDIO_HOME. Run the commands above. The bridge shares model files and the CLI with the desktop app. It does not provide a remote account, cloud credits or a video model.

## AKTAN Studio MCP · RTX 4050

[Local MCP · 6 backends / 11 tools](local-studio/README.md) · [Lava Run · 15 s · MP4 + source](demos/skyrun/README.md)
