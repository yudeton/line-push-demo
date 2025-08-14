
import os
import hmac
import base64
import json
from hashlib import sha256
from typing import Any, Dict
from flask import Flask, request, abort
from dotenv import load_dotenv

load_dotenv()

CHANNEL_SECRET = os.getenv("LINE_CHANNEL_SECRET", "")
CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN", "")
ADMIN_BROADCAST_TOKEN = os.getenv("ADMIN_BROADCAST_TOKEN", "")
BROADCAST_URL = "https://api.line.me/v2/bot/message/broadcast"
import requests
import json as _json
app = Flask(__name__)

def verify_signature(channel_secret: str, body: bytes, signature: str) -> bool:
    mac = hmac.new(channel_secret.encode("utf-8"), body, sha256).digest()
    expected = base64.b64encode(mac).decode("utf-8")
    # LINE 的 Header 可能帶多個簽章值（逗號分隔）；我們接受任一個匹配
    candidates = [s.strip() for s in signature.split(",")] if signature else []
    return expected in candidates

@app.route("/healthz", methods=["GET"])
def healthz():
    return {"status": "ok"}

@app.route("/webhook/line", methods=["POST"])
def line_webhook():
    if not CHANNEL_SECRET:
        abort(500, "LINE_CHANNEL_SECRET 未設定")

    signature = request.headers.get("X-Line-Signature", "")
    body = request.get_data()  # bytes
    if not verify_signature(CHANNEL_SECRET, body, signature):
        abort(401, "Invalid signature")

    data = request.get_json(force=True, silent=True) or {}
    print("=== Incoming LINE Webhook ===")
    print(json.dumps(data, ensure_ascii=False, indent=2))

    # 嘗試把第一則事件的來源打印得更直觀
    events = data.get("events") or []
    if events:
        src = events[0].get("source") or {}
        src_type = src.get("type")
        uid = src.get("userId")
        gid = src.get("groupId")
        rid = src.get("roomId")
        print(f"[Source] type={src_type} userId={uid} groupId={gid} roomId={rid}")
        print("➡️  請複製上列 ID，填入 .env 的 TARGET_ID 後執行 demo_push.py 測試推播。")

    return {"ok": True}

@app.route("/admin/broadcast", methods=["POST"])
def admin_broadcast():
    # Simple header token to protect this admin endpoint
    token = request.headers.get("X-Admin-Token", "")
    if not ADMIN_BROADCAST_TOKEN or token != ADMIN_BROADCAST_TOKEN:
        abort(401, "Unauthorized: invalid admin token")

    if not CHANNEL_ACCESS_TOKEN:
        abort(500, "LINE_CHANNEL_ACCESS_TOKEN 未設定")

    data = request.get_json(force=True, silent=True) or {}

    # Accept either a single text via `text`, or full `messages` array
    messages = data.get("messages")
    text = data.get("text")
    notification_disabled = bool(data.get("notificationDisabled", False))

    if not messages:
        if not text:
            abort(400, "請提供 text 或 messages")
        # Trim to LINE text max size safety (2000 chars)
        messages = [{"type": "text", "text": str(text)[:2000]}]

    headers = {
        "Authorization": f"Bearer {CHANNEL_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }
    body = {
        "messages": messages,
        "notificationDisabled": notification_disabled,
    }
    resp = requests.post(BROADCAST_URL, headers=headers, data=_json.dumps(body), timeout=20)
    ok = resp.status_code == 200
    return {
        "ok": ok,
        "status": resp.status_code,
        "response": resp.text,
    }, (200 if ok else resp.status_code)

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    print(f"Starting webhook on http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port)
