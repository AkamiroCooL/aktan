"""YouTube publisher: validates videos + metadata against YouTube rules, uploads, notifies.

Usage:
  py publish.py --auth                         one-time OAuth login
  py publish.py --video clip.mp4 [--dry-run]   one video (metadata from clip.json)
  py publish.py --folder D:\\ready [--dry-run]  every video in the folder
"""
import argparse
import json
import os
import random
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CONFIG = SKILL_DIR / "config"
CLIENT_SECRET = CONFIG / "client_secret.json"
TOKEN = CONFIG / "token.json"
LOG = SKILL_DIR / "publish.log"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube"]
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".wmv", ".flv", ".mpeg", ".mpg"}
PRIVACY = {"public", "private", "unlisted"}

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def log(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
    print(line)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


# ---------- probing & validation ----------

def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height:stream_side_data=rotation:format=duration",
         "-of", "json", str(path)],
        capture_output=True, text=True, encoding="utf-8")
    if out.returncode != 0:
        raise RuntimeError(f"ffprobe не смог прочитать файл: {out.stderr.strip()}")
    data = json.loads(out.stdout)
    st = data["streams"][0]
    w, h = st["width"], st["height"]
    for sd in st.get("side_data_list", []) or []:
        if abs(int(sd.get("rotation", 0))) in (90, 270):
            w, h = h, w
    return {"width": w, "height": h, "duration": float(data["format"]["duration"])}


def count_hashtags(text):
    return sum(1 for word in text.split() if word.startswith("#") and len(word) > 1)


def tags_length(tags):
    # YouTube counts quotes around tags containing spaces, plus separating commas
    return sum(len(t) + (2 if " " in t else 0) for t in tags) + max(len(tags) - 1, 0)


def validate(video, meta):
    errors, warns = [], []
    info = probe(video)
    is_short = info["height"] >= info["width"] and info["duration"] <= 180
    if info["height"] >= info["width"] and info["duration"] > 180:
        warns.append(f"вертикальное видео {info['duration']:.0f} с > 3 мин — будет обычным видео, не Short")
    if info["duration"] > 15 * 60:
        warns.append("длиннее 15 мин — канал должен быть подтверждён по телефону")
    if video.stat().st_size > 256 * 1024 ** 3:
        errors.append("файл больше 256 ГБ")

    title = meta.get("title") or ""
    if not title.strip():
        errors.append("пустой title")
    if len(title) > 100:
        errors.append(f"title {len(title)} символов (макс 100)")
    desc = meta.get("description") or ""
    if len(desc.encode("utf-8")) > 5000:
        errors.append(f"description {len(desc.encode('utf-8'))} байт (макс 5000)")
    for name, val in (("title", title), ("description", desc)):
        if "<" in val or ">" in val:
            errors.append(f"{name} содержит < или > — YouTube их не принимает")
    if count_hashtags(title + " " + desc) > 15:
        errors.append("больше 15 хештегов — YouTube проигнорирует их все")

    tags = meta.get("tags") or []
    if not isinstance(tags, list):
        errors.append("tags должен быть списком")
    elif tags_length(tags) > 500:
        errors.append(f"теги суммарно {tags_length(tags)} символов (макс 500)")
    if any("<" in t or ">" in t for t in tags if isinstance(t, str)):
        errors.append("теги содержат < или >")

    if not str(meta.get("category_id", "22")).isdigit():
        errors.append("category_id должен быть числом (22 = People & Blogs)")
    privacy = meta.get("privacy", "public")
    if privacy not in PRIVACY:
        errors.append(f"privacy должен быть одним из {sorted(PRIVACY)}")
    for key in ("made_for_kids", "synthetic_media"):
        if not isinstance(meta.get(key), bool):
            errors.append(f"{key} нужно указать явно: true или false")

    publish_at = meta.get("publish_at")
    if publish_at:
        try:
            dt = datetime.fromisoformat(publish_at)
            if dt.tzinfo is None:
                errors.append("publish_at без часового пояса (пример 2026-11-23T18:00:00+05:00)")
            elif dt <= datetime.now(timezone.utc):
                errors.append("publish_at в прошлом")
        except ValueError:
            errors.append("publish_at не в формате ISO-8601")

    thumb = meta.get("thumbnail")
    if thumb:
        tp = (video.parent / thumb) if not Path(thumb).is_absolute() else Path(thumb)
        if is_short:
            warns.append("обложку для Shorts через API поставить нельзя — будет проигнорирована")
        elif not tp.exists():
            errors.append(f"обложка не найдена: {tp}")
        elif tp.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            errors.append("обложка должна быть JPG или PNG")
        elif tp.stat().st_size > 2 * 1024 * 1024:
            errors.append("обложка больше 2 МБ")
    return info, is_short, errors, warns


def find_jobs(args):
    if args.video:
        videos = [Path(args.video)]
    else:
        folder = Path(args.folder)
        videos = sorted(p for p in folder.iterdir() if p.suffix.lower() in VIDEO_EXT)
    jobs = []
    for v in videos:
        v = v.resolve()
        meta_path = Path(args.meta) if args.meta else v.with_suffix(".json")
        done_path = v.with_name(v.stem + ".published.json")
        jobs.append((v, meta_path, done_path))
    return jobs


# ---------- YouTube API ----------

def get_service(interactive=False):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    creds = None
    if TOKEN.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds or not creds.valid:
        if not interactive:
            raise RuntimeError("нет авторизации — запустите publish.py --auth (см. SETUP.md)")
        if not CLIENT_SECRET.exists():
            raise RuntimeError(f"нет {CLIENT_SECRET} — см. SETUP.md")
        flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), SCOPES)
        creds = flow.run_local_server(port=0)
    CONFIG.mkdir(exist_ok=True)
    TOKEN.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def upload(yt, video, meta, is_short):
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    publish_at = meta.get("publish_at")
    status = {
        "privacyStatus": "private" if publish_at else meta.get("privacy", "public"),
        "selfDeclaredMadeForKids": meta["made_for_kids"],
        "containsSyntheticMedia": meta["synthetic_media"],
        "embeddable": True,
        "license": "youtube",
    }
    if publish_at:
        status["publishAt"] = datetime.fromisoformat(publish_at).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    snippet = {
        "title": meta["title"],
        "description": meta.get("description", ""),
        "tags": meta.get("tags", []),
        "categoryId": str(meta.get("category_id", "22")),
    }
    if meta.get("language"):
        snippet["defaultLanguage"] = meta["language"]
        snippet["defaultAudioLanguage"] = meta["language"]

    req = yt.videos().insert(
        part="snippet,status",
        body={"snippet": snippet, "status": status},
        notifySubscribers=meta.get("notify_subscribers", True),
        media_body=MediaFileUpload(str(video), chunksize=16 * 1024 * 1024, resumable=True),
    )
    response, retry = None, 0
    while response is None:
        try:
            st, response = req.next_chunk()
            if st:
                print(f"  загружено {st.progress() * 100:.0f}%", flush=True)
        except HttpError as e:
            if e.resp.status in (500, 502, 503, 504) and retry < 8:
                retry += 1
                time.sleep(min(2 ** retry, 60) + random.random())
                continue
            raise
        except (ConnectionError, TimeoutError, OSError):
            if retry < 8:
                retry += 1
                time.sleep(min(2 ** retry, 60) + random.random())
                continue
            raise
    vid = response["id"]

    notes = []
    thumb = meta.get("thumbnail")
    if thumb and not is_short:
        tp = (video.parent / thumb) if not Path(thumb).is_absolute() else Path(thumb)
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(tp))).execute()
        except HttpError as e:
            notes.append(f"обложка не установлена: {e.reason if hasattr(e, 'reason') else e}")
    if meta.get("playlist_id"):
        try:
            yt.playlistItems().insert(part="snippet", body={"snippet": {
                "playlistId": meta["playlist_id"],
                "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
        except HttpError as e:
            notes.append(f"в плейлист не добавлено: {e}")

    actual = response.get("status", {}).get("privacyStatus")
    url = f"https://youtube.com/shorts/{vid}" if is_short else f"https://youtu.be/{vid}"
    return {"id": vid, "url": url, "short": is_short, "privacy": actual,
            "requested_privacy": meta.get("privacy", "public"), "publish_at": publish_at,
            "uploaded_at": datetime.now().isoformat(timespec="seconds"), "notes": notes}


# ---------- notifications ----------

def toast(title, text):
    def esc(s):
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("'", "''")
    ps = f"""
[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null
[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] > $null
$x = New-Object Windows.Data.Xml.Dom.XmlDocument
$x.LoadXml('<toast><visual><binding template="ToastGeneric"><text>{esc(title)}</text><text>{esc(text)}</text></binding></visual></toast>')
$app = '{{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}}\\WindowsPowerShell\\v1.0\\powershell.exe'
[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($app).Show([Windows.UI.Notifications.ToastNotification]::new($x))
"""
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                   capture_output=True)


def telegram(text):
    if os.getenv("AKTAN_NOTIFY_TELEGRAM") != "1": return
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return
    data = urllib.parse.urlencode({"chat_id": chat, "text": text,
                                   "disable_web_page_preview": "true"}).encode()
    try:
        urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", data, timeout=15)
    except Exception as e:
        log(f"Telegram не отправлен: {e}")


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--auth", action="store_true")
    g.add_argument("--video")
    g.add_argument("--folder")
    g.add_argument("--notify", nargs=2, metavar=("TITLE", "TEXT"),
                   help="только отправить уведомление (Windows + Telegram)")
    ap.add_argument("--meta", help="путь к JSON метаданных (по умолчанию <видео>.json)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="залить даже если есть .published.json")
    args = ap.parse_args()

    if args.notify:
        title, text = args.notify
        log(f"{title} | {text}")
        toast(title, text[:250])
        telegram(title + "\n\n" + text)
        return 0

    if args.auth:
        get_service(interactive=True)
        print("Авторизация сохранена в", TOKEN)
        return 0

    jobs = find_jobs(args)
    if not jobs:
        print("Видео не найдено")
        return 1

    plan, failed = [], 0
    for video, meta_path, done_path in jobs:
        print(f"\n== {video.name}")
        if done_path.exists() and not args.force:
            print(f"  SKIP уже опубликовано ({done_path.name})")
            continue
        if not video.exists():
            print("  ERROR файл не найден"); failed += 1; continue
        if not meta_path.exists():
            print(f"  ERROR нет метаданных {meta_path.name} (см. metadata.example.json)"); failed += 1; continue
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8-sig"))
            info, is_short, errors, warns = validate(video, meta)
        except Exception as e:
            print(f"  ERROR {e}"); failed += 1; continue
        kind = "SHORT" if is_short else "VIDEO"
        when = meta.get("publish_at") or meta.get("privacy", "public")
        print(f"  {kind} {info['width']}x{info['height']} {info['duration']:.0f}s | «{meta.get('title')}» | {when}"
              f" | kids={meta.get('made_for_kids')} ai={meta.get('synthetic_media')}")
        for w in warns:
            print(f"  WARN {w}")
        for e in errors:
            print(f"  ERROR {e}")
        if errors:
            failed += 1
        else:
            plan.append((video, meta, done_path, is_short))

    if args.dry_run:
        print(f"\nDRY-RUN: готово к загрузке {len(plan)}, с ошибками {failed}")
        return 1 if failed else 0

    if not plan:
        return 1
    yt = get_service()
    results = []
    for video, meta, done_path, is_short in plan:
        log(f"Загрузка {video.name}")
        try:
            res = upload(yt, video, meta, is_short)
        except Exception as e:
            msg = str(e)
            log(f"ОШИБКА {video.name}: {msg}")
            results.append(f"❌ {video.name}: {msg[:150]}")
            failed += 1
            if "quotaExceeded" in msg or "uploadLimitExceeded" in msg:
                log("Квота/лимит исчерпаны — остановка")
                break
            continue
        done_path.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        log(f"OK {video.name} -> {res['url']} ({res['privacy']})")
        state = f"запланирован на {res['publish_at']}" if res["publish_at"] else res["privacy"]
        if res["requested_privacy"] == "public" and res["privacy"] == "private" and not res["publish_at"]:
            state += " (проект API не прошёл аудит — сделайте публичным в Studio)"
        line = f"✅ {'Short' if is_short else 'Видео'} «{meta['title']}» — {state}\n{res['url']}"
        for n in res["notes"]:
            line += f"\n⚠ {n}"
        results.append(line)

    ok = len(results) - sum(1 for r in results if r.startswith("❌"))
    summary = f"YouTube: опубликовано {ok}, ошибок {failed}"
    print("\n" + summary + "\n" + "\n".join(results))
    toast(summary, "\n".join(r.split("\n")[0] for r in results)[:250])
    telegram(summary + "\n\n" + "\n\n".join(results))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
