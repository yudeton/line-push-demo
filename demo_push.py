
import os
import json
import sys
import hmac
import base64
from hashlib import sha256
from typing import Dict, Any
import requests
from dotenv import load_dotenv

load_dotenv()

CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN", "")
TARGET_ID = os.getenv("TARGET_ID", "")

PUSH_URL = "https://api.line.me/v2/bot/message/push"

def push_text(to: str, text: str) -> Dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {CHANNEL_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    body = {
        "to": to,
        "messages": [{"type": "text", "text": text[:2000]}]  # 安全起見裁到 2000 字元
    }
    resp = requests.post(PUSH_URL, headers=headers, data=json.dumps(body), timeout=15)
    ok = resp.status_code == 200
    return {
        "ok": ok,
        "status": resp.status_code,
        "text": resp.text
    }

if __name__ == "__main__":
    if not CHANNEL_ACCESS_TOKEN:
        print("[ERR] LINE_CHANNEL_ACCESS_TOKEN 未設定")
        sys.exit(1)
    if not TARGET_ID:
        print("[ERR] TARGET_ID 未設定，請先填入 userId / groupId / roomId")
        sys.exit(1)

    message = "Hello from LINE push demo!"
    if len(sys.argv) >= 2:
        message = " ".join(sys.argv[1:])

    result = push_text(TARGET_ID, message)
    print("[RESULT]", result)
    if not result["ok"]:
        print("可能原因：")
        print(" - TARGET_ID 錯誤或 Bot 不在該群/聊天室")
        print(" - 帳號未加好友 / 被封鎖")
        print(" - Channel access token 不正確 / 權限不足")
        print(" - 觸發頻率過高（429），請稍後再試")
