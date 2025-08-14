import os
import sys
import json
import argparse
import time
from typing import Dict, Any

import requests
import schedule
from dotenv import load_dotenv


load_dotenv()

CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN", "")
DEFAULT_TARGET_ID = os.getenv("TARGET_ID", "")
PUSH_URL = "https://api.line.me/v2/bot/message/push"


def push_text(to: str, text: str) -> Dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {CHANNEL_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }
    body = {
        "to": to,
        "messages": [{"type": "text", "text": text[:2000]}],
    }
    resp = requests.post(PUSH_URL, headers=headers, data=json.dumps(body), timeout=15)
    ok = resp.status_code == 200
    return {"ok": ok, "status": resp.status_code, "text": resp.text}


def job(to: str, message: str):
    result = push_text(to, message)
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] push result -> {result}")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Schedule LINE push messages by interval or daily time"
    )
    p.add_argument("--to", help="Target ID (overrides env TARGET_ID)", default=None)
    p.add_argument("--message", "-m", help="Message text to send", required=True)

    grp = p.add_mutually_exclusive_group(required=True)
    grp.add_argument("--every-sec", type=int, help="Send every N seconds")
    grp.add_argument("--every-min", type=int, help="Send every N minutes")
    grp.add_argument("--every-hour", type=int, help="Send every N hours")
    grp.add_argument("--at", help="Send daily at HH:MM (24h)")

    p.add_argument(
        "--start-after",
        type=int,
        default=0,
        help="Delay start by N seconds (optional)",
    )
    return p.parse_args()


if __name__ == "__main__":
    if not CHANNEL_ACCESS_TOKEN:
        print("[ERR] LINE_CHANNEL_ACCESS_TOKEN 未設定")
        sys.exit(1)

    args = parse_args()
    target_id = args.to or DEFAULT_TARGET_ID
    if not target_id:
        print("[ERR] 未提供 --to 且 .env 中沒有 TARGET_ID")
        sys.exit(1)

    # Optional initial delay
    if args.start_after > 0:
        print(f"Delaying start for {args.start_after}s...")
        time.sleep(args.start_after)

    # Register schedule
    if args.every_sec:
        schedule.every(args.every_sec).seconds.do(job, target_id, args.message)
        print(f"Scheduled: every {args.every_sec} seconds")
    elif args.every_min:
        schedule.every(args.every_min).minutes.do(job, target_id, args.message)
        print(f"Scheduled: every {args.every_min} minutes")
    elif args.every_hour:
        schedule.every(args.every_hour).hours.do(job, target_id, args.message)
        print(f"Scheduled: every {args.every_hour} hours")
    elif args.at:
        schedule.every().day.at(args.at).do(job, target_id, args.message)
        print(f"Scheduled: every day at {args.at}")

    print("Scheduler started. Press Ctrl+C to stop.")
    try:
        while True:
            schedule.run_pending()
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nBye")

