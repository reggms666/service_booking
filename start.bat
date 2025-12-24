@"
@echo off
echo Установка и запуск Service Booking Application...
echo.

REM Проверяем Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Ошибка: Python не установлен или не добавлен в PATH
    echo Установите Python с сайта python.org
    pause
    exit /b 1
)

REM Создаем виртуальное окружение если его нет
if not exist "venv" (
    echo Создаю виртуальное окружение...
    python -m venv venv
)

REM Активируем виртуальное окружение
echo Активация виртуального окружения...
call venv\Scripts\activate.bat

REM Устанавливаем зависимости
echo Установка зависимостей...
pip install fastapi uvicorn[standard] --quiet

REM Запускаем приложение
echo.
echo ========================================
echo Приложение запускается...
echo Откройте браузер и перейдите по адресу:
echo http://localhost:8000
echo ========================================
echo.
echo Для остановки нажмите Ctrl+C
echo.

python main.py

pause