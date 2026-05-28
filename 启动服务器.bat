@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 启动无碍科普网页服务器...
echo 访问: http://localhost:8888
echo 按 Ctrl+C 停止
echo.
python server.py
pause
