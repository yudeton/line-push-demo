
@echo off
setlocal
if not exist venv (
    py -m venv venv
)
call venv\Scripts\activate
pip install -r requirements.txt
if "%~1"=="" (
    python demo_push.py "這是測試訊息 from send_demo.bat"
) else (
    python demo_push.py %*
)
