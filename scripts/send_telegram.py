#!/usr/bin/env python3
"""Send a Telegram alert (text and optional file) through your own bot.

Reuses the Telegram plugin's saved settings, so nothing secret goes on the
command line:
  token   -> env TELEGRAM_BOT_TOKEN, else ~/.claude/channels/telegram/.env
  chat id -> --chat, else env/.env TELEGRAM_ALERT_CHAT_ID, else every DM id in
             ~/.claude/channels/telegram/access.json "allowFrom" (paired users)

Usage:
  python send_telegram.py --text-file alert.txt [--file report.html]
  python send_telegram.py --text "hello" --dry-run

Text is sent as Telegram HTML (allowed tags: b, i, u, s, a, code, pre).
Exit codes: 0 sent, 2 not configured, 3 Telegram API error.
"""
import argparse, json, os, sys, uuid, urllib.request, urllib.error
from pathlib import Path

STATE = Path(os.environ.get("TELEGRAM_STATE_DIR", Path.home() / ".claude" / "channels" / "telegram"))


def read_env():
    env = {}
    p = STATE / ".env"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def chats(arg, env):
    if arg:
        return [arg]
    cid = os.environ.get("TELEGRAM_ALERT_CHAT_ID") or env.get("TELEGRAM_ALERT_CHAT_ID")
    if cid:
        return [c.strip() for c in cid.split(",") if c.strip()]
    p = STATE / "access.json"
    if p.exists():
        try:
            return [str(x) for x in json.loads(p.read_text(encoding="utf-8")).get("allowFrom", [])]
        except json.JSONDecodeError:
            pass
    return []


def call(token, method, data=None, files=None):
    url = f"https://api.telegram.org/bot{token}/{method}"
    if files:
        b = uuid.uuid4().hex
        body = b""
        for k, v in (data or {}).items():
            body += f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
        for k, path in files.items():
            body += (f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"; filename=\"{Path(path).name}\"\r\n"
                     "Content-Type: application/octet-stream\r\n\r\n").encode() + Path(path).read_bytes() + b"\r\n"
        body += f"--{b}--\r\n".encode()
        req = urllib.request.Request(url, body, {"Content-Type": f"multipart/form-data; boundary={b}"})
    else:
        req = urllib.request.Request(url, json.dumps(data or {}).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return json.loads(e.read() or b"{}") or {"ok": False, "description": str(e)}


def chunks(text, n=3900):
    out, cur = [], ""
    for line in text.splitlines(keepends=True):
        if len(cur) + len(line) > n and cur:
            out.append(cur); cur = ""
        cur += line
    if cur:
        out.append(cur)
    return out or [""]


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--text"); g.add_argument("--text-file")
    ap.add_argument("--file", action="append", default=[], help="attach a document (repeatable)")
    ap.add_argument("--chat")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    env = read_env()
    token = os.environ.get("TELEGRAM_BOT_TOKEN") or env.get("TELEGRAM_BOT_TOKEN")
    ids = chats(a.chat, env)
    if not token or not ids:
        print("TELEGRAM_NOT_CONFIGURED: need a bot token (run /telegram:configure <token>) "
              "and a paired chat (DM the bot, then /telegram:access pair <code>).", file=sys.stderr)
        sys.exit(2)
    text = a.text if a.text is not None else Path(a.text_file).read_text(encoding="utf-8")
    if a.dry_run:
        print(f"Would send {len(chunks(text))} message(s) and {len(a.file)} file(s) to {len(ids)} chat(s).")
        return
    ok = True
    for cid in ids:
        for part in chunks(text):
            r = call(token, "sendMessage", {"chat_id": cid, "text": part, "parse_mode": "HTML",
                                             "disable_web_page_preview": True})
            if not r.get("ok"):  # retry as plain text if HTML parsing failed
                r = call(token, "sendMessage", {"chat_id": cid, "text": part})
            ok &= bool(r.get("ok"))
            if not r.get("ok"):
                print("Telegram error:", r.get("description"), file=sys.stderr)
        for f in a.file:
            r = call(token, "sendDocument", {"chat_id": cid}, {"document": f})
            ok &= bool(r.get("ok"))
            if not r.get("ok"):
                print("Telegram error (file):", r.get("description"), file=sys.stderr)
    print("sent" if ok else "partial failure")
    sys.exit(0 if ok else 3)


if __name__ == "__main__":
    main()
