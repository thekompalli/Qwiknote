@echo off
setlocal

:: Define the base directory
set "BASE_DIR=qwiknote"

:: Create the base directory
echo Creating base directory: %BASE_DIR%
mkdir "%BASE_DIR%" 2>nul
if %errorlevel% neq 0 (
    echo Error: Could not create base directory. Exiting.
    goto :eof
)

:: Create backend directories and files
echo.
echo Creating backend structure...
mkdir "%BASE_DIR%\backend\app\api" 2>nul
mkdir "%BASE_DIR%\backend\app\core" 2>nul
mkdir "%BASE_DIR%\backend\app\utils" 2>nul

:: Backend files
type nul > "%BASE_DIR%\backend\app\__init__.py"
type nul > "%BASE_DIR%\backend\app\main.py"
type nul > "%BASE_DIR%\backend\app\config.py"
type nul > "%BASE_DIR%\backend\app\models.py"
type nul > "%BASE_DIR%\backend\app\api\__init__.py"
type nul > "%BASE_DIR%\backend\app\api\notes.py"
type nul > "%BASE_DIR%\backend\app\api\websocket.py"
type nul > "%BASE_DIR%\backend\app\api\files.py"
type nul > "%BASE_DIR%\backend\app\core\__init__.py"
type nul > "%BASE_DIR%\backend\app\core\redis_client.py"
type nul > "%BASE_DIR%\backend\app\core\storage.py"
type nul > "%BASE_DIR%\backend\app\core\cleanup.py"
type nul > "%BASE_DIR%\backend\app\utils\__init__.py"
type nul > "%BASE_DIR%\backend\app\utils\qr_generator.py"
type nul > "%BASE_DIR%\backend\app\utils\validators.py"
type nul > "%BASE_DIR%\backend\requirements.txt"
type nul > "%BASE_DIR%\backend\Dockerfile"

:: Create frontend directories and files
echo.
echo Creating frontend structure...
mkdir "%BASE_DIR%\frontend\pages" 2>nul
mkdir "%BASE_DIR%\frontend\components" 2>nul
mkdir "%BASE_DIR%\frontend\static" 2>nul

:: Frontend files
type nul > "%BASE_DIR%\frontend\app.py"
type nul > "%BASE_DIR%\frontend\pages\reader.py"
type nul > "%BASE_DIR%\frontend\components\__init__.py"
type nul > "%BASE_DIR%\frontend\components\editor.py"
type nul > "%BASE_DIR%\frontend\components\qr_display.py"
type nul > "%BASE_DIR%\frontend\static\style.css"
type nul > "%BASE_DIR%\frontend\static\script.js"
type nul > "%BASE_DIR%\frontend\requirements.txt"
type nul > "%BASE_DIR%\frontend\Dockerfile"

:: Create root level files
echo.
echo Creating root level files...
type nul > "%BASE_DIR%\docker-compose.yml"
type nul > "%BASE_DIR%\.env.example"
type nul > "%BASE_DIR%\README.md"
type nul > "%BASE_DIR%\.gitignore"

echo.
echo Directory and file structure for QwikNote created successfully in "%BASE_DIR%\"
echo.
echo You can now navigate into the "%BASE_DIR%" directory.
pause
