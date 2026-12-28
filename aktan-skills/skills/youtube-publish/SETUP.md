# Настройка (один раз, ~10 минут)

1. Установить библиотеки:
   ```
   & "$env:LOCALAPPDATA/Programs/Python/Python312/python.exe" -m pip install --upgrade google-api-python-client google-auth-oauthlib google-auth-httplib2
   ```
2. https://console.cloud.google.com/ → создать проект → **APIs & Services → Library** → включить **YouTube Data API v3**.
3. **OAuth consent screen**: тип External, добавить свой Google-аккаунт в **Test users**.
4. **Credentials → Create credentials → OAuth client ID → Desktop app** → скачать JSON и
   сохранить как `~/.codex/skills/youtube-publish/config/client_secret.json`.
5. Авторизоваться (откроется браузер, выбрать канал):
   ```
   & "$env:LOCALAPPDATA/Programs/Python/Python312/python.exe" "$env:USERPROFILE\.codex\skills\youtube-publish\scripts\publish.py" --auth
   ```
   Появится `config/token.json`. Никому его не передавать.

## Чтобы видео сразу были публичными

Без аудита Google все видео, залитые через API, становятся приватными.
Подать заявку: https://support.google.com/youtube/contact/yt_api_form (YouTube API Services – Audit and Quota Extension).
До одобрения: скрипт заливает, а видимость переключается в YouTube Studio одним кликом.

## Уведомления в Telegram (необязательно)

Создать бота через @BotFather, узнать свой chat id (например, через @userinfobot), затем:
```
setx TELEGRAM_BOT_TOKEN "токен"
setx TELEGRAM_CHAT_ID "id"
```
