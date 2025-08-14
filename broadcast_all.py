import os
import sys
import json
import argparse
from typing import Any, Dict, List

import requests
from dotenv import load_dotenv


load_dotenv()

CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN", "")
BROADCAST_URL = "https://api.line.me/v2/bot/message/broadcast"


def broadcast_messages(messages: List[Dict[str, Any]], notification_disabled: bool = False) -> Dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {CHANNEL_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }
    body = {
        "messages": messages,
        "notificationDisabled": notification_disabled,
    }
    resp = requests.post(BROADCAST_URL, headers=headers, data=json.dumps(body), timeout=20)
    return {
        "ok": resp.status_code == 200,
        "status": resp.status_code,
        "text": resp.text,
    }


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Broadcast a message to all LINE friends (unblocked)")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", "-t", help="Text to broadcast")
    group.add_argument("--json", help="Raw JSON string for messages array (advanced)")
    p.add_argument("--silent", action="store_true", help="Disable push notification (notificationDisabled=true)")
    return p.parse_args()


if __name__ == "__main__":
    if not CHANNEL_ACCESS_TOKEN:
        print("[ERR] LINE_CHANNEL_ACCESS_TOKEN 未設定")
        sys.exit(1)

    args = parse_args()

    if args.text:
        messages = [{"type": "text", "text": args.text[:2000]}]
    else:
        try:
            parsed = json.loads(args.json)
            if not isinstance(parsed, list):
                raise ValueError("--json 必須是一個 messages 陣列")
            messages = parsed
        except Exception as e:
            print(f"[ERR] 無法解析 --json: {e}")
            sys.exit(1)

    result = broadcast_messages(messages, notification_disabled=args.silent)
    print("[RESULT]", result)
    if not result["ok"]:
        print("可能原因：")
        print(" - Channel access token 不正確 / 權限不足（需 Messaging API）")
        print(" - 當月訊息額度已滿或被速率限制（429）")
        print(" - message 格式錯誤，請參考 Messaging API 規格")

