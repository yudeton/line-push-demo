
LINE 推播小 Demo（僅文字）
==================================
這是一個最小可行的測試包，讓你驗證「LINE Messaging API 的 push 是否能送達」。

內容包含：
1) demo_push.py —— 不用架 webhook，直接對已知 ID（userId / groupId / roomId）推送文字。
2) demo_webhook.py —— 超小型 Flask Webhook，用來取得你的 userId / groupId / roomId（選用）。
3) .env.example —— 範例環境變數檔（請複製為 .env 並填入）。
4) requirements.txt —— 所需套件。
5) send_demo.bat —— Windows 一鍵安裝相依並送出測試推播。
6) scheduler_push.py —— 簡易排程推播（每 N 秒/分/時，或每日 HH:MM）。
7) broadcast_all.py —— 一鍵廣播（對所有好友廣播，不需指定 ID）。

⚠️ 重要前置：
- 你需要先在 LINE Developers 建立「Messaging API Channel」，拿到 Channel access token 與 Channel secret。
- 測試「個人對話（userId）」時，請先用手機加你的 Bot 為好友。
- 沒有 ID？請先跑 demo_webhook.py（步驟 B）抓一次 ID。

A) 直接送出測試推播（你已經有目標 ID）
--------------------------------------------------
1. 複製 .env.example 為 .env，填入：
   LINE_CHANNEL_ACCESS_TOKEN=你的 token
   LINE_CHANNEL_SECRET=你的 secret（僅 webhook 需要，但可先放著）
   TARGET_ID=Uxxxx 或 Gxxxx 或 Rxxxx
2. 在此資料夾開啟終端機（Windows 可直接雙擊 send_demo.bat 或：）
   py -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python demo_push.py "這是測試訊息 from demo"
3. 查看手機是否收到訊息。

B) 先取得 userId / groupId / roomId（可選）
--------------------------------------------------
1. 先把 .env 填好 LINE_CHANNEL_SECRET（與 A 同）
2. 執行：
   py -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python demo_webhook.py
3. 取得一個可公開網址（擇一）：
   - ngrok：ngrok http 5001
   - cloudflared：cloudflared tunnel --url http://localhost:5001
4. 到 LINE Developers 後台，把 Webhook URL 設為：
   {你的公開網址}/webhook/line
   並啟用 Use webhook。
5. 用手機對 Bot 做以下任一動作：加好友 / 把 Bot 加進群組 / 在群聊發一則訊息。
   終端機會印出收到的事件與 source（userId / groupId / roomId）。
   複製該 ID 以便 A 步驟測推播。

Ｃ) 定時推播（排程 DEMO）
--------------------------------------------------
支援四種方式擇一：
- 每 N 秒：--every-sec N
- 每 N 分：--every-min N
- 每 N 小時：--every-hour N
- 每日固定時間：--at HH:MM（24h）

用法示例（先完成 A 的環境準備）：
1. 啟動每 5 分鐘推送一次：
   python scheduler_push.py -m "這是每 5 分鐘的提醒" --every-min 5

2. 每日 09:00 推送一次：
   python scheduler_push.py -m "早安！每日提醒" --at 09:00

3. 指定目標 ID（不使用 .env 的 TARGET_ID）：
   python scheduler_push.py -m "臨時指定目標" --every-min 1 --to Uxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

4. 延後 N 秒再開始排程（例如容器啟動後等其他服務先就緒）：
   python scheduler_push.py -m "延後開始" --every-min 10 --start-after 30

執行後終端機將持續運作，按 Ctrl+C 可中止。

測試 OK 後，若需要，我可以把這個 demo 收斂成你專案中的 service / route 風格。

D) 一鍵廣播（所有好友）
--------------------------------------------------
方式一：CLI 腳本（最簡單）
1. 準備環境（同 A）：已安裝相依並設定 .env 的 LINE_CHANNEL_ACCESS_TOKEN。
2. 執行純文字廣播：
   python broadcast_all.py -t "這是廣播訊息（所有好友）"
3. 以 JSON 自訂複合訊息（Flex、貼圖等；請傳入 messages 陣列）：
   python broadcast_all.py --json "[{\"type\":\"text\",\"text\":\"Hello\"}]"
4. 靜默推播（不通知）：
   python broadcast_all.py -t "夜間靜默廣播" --silent

方式二：HTTP API 路由（需保護好 Token）
1. 在 .env 設定 ADMIN_BROADCAST_TOKEN（任意安全字串）。
2. 啟動 Flask：
   python demo_webhook.py
3. 呼叫 API（以 curl 為例）：
   - 純文字：
     curl -X POST http://127.0.0.1:5001/admin/broadcast \
       -H "Content-Type: application/json" \
       -H "X-Admin-Token: $ADMIN_BROADCAST_TOKEN" \
       -d '{"text":"這是廣播訊息！","notificationDisabled":false}'
   - 自訂 messages 陣列：
     curl -X POST http://127.0.0.1:5001/admin/broadcast \
       -H "Content-Type: application/json" \
       -H "X-Admin-Token: $ADMIN_BROADCAST_TOKEN" \
       -d '{"messages":[{"type":"text","text":"Hello"}]}'
備註：
- 廣播對象為「所有已加你為好友且未封鎖」的用戶。
- 廣播會計入你官方帳號的當月訊息額度與計費。
- LINE 對 body 的 messages 陣列有嚴格格式，若錯誤會回 400。
