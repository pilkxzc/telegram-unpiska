@echo off
chcp 65001 >nul
cls
echo Telegram Unlink Bot - MULTI-ACCOUNT
echo ===================================
echo.
echo Checking Python availability...
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python not found!
    echo Install Python from https://python.org
    pause
    exit /b 1
)

echo Python found!
echo.
echo Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo Error installing dependencies!
    pause
    exit /b 1
)

echo.
echo Dependencies installed!
echo.
echo Starting bot...
echo.
echo 🎯 Features:
echo    - Add multiple accounts
echo    - Auto-save sessions
echo    - Leave all channels and groups
echo.
echo.
echo Checking for .env file...
if not exist ".env" (
    echo.
    echo ⚠️  Warning: .env file not found!
    echo    Please create .env file with your Telegram API credentials
    echo    Copy env_example.txt to .env and fill in your API_ID and API_HASH
    echo.
    echo Creating .env from template...
    copy "env_example.txt" ".env" >nul
    if exist ".env" (
        echo ✅ .env file created from template
        echo    Please edit .env and add your actual API credentials
        echo    Then run this script again
        pause
        exit /b 1
    ) else (
        echo ❌ Failed to create .env file
        pause
        exit /b 1
    )
)
echo ✅ .env file found
echo.
python telegram_unlink_bot.py

echo.
echo Bot stopped. Press any key to exit...
pause >nul 