@echo off
setlocal
cd /d "%~dp0backend"

if not exist ".env" (
  echo Creating backend\.env with safe local defaults...
  copy ".env.example" ".env" >nul
)

if exist "venv\Scripts\activate.bat" (
  call "venv\Scripts\activate.bat"
)

python -c "import flask, flask_cors, flask_sqlalchemy, flask_jwt_extended" >nul 2>&1
if errorlevel 1 (
  echo.
  echo Backend Python packages are missing.
  echo Run: python -m pip install -r requirements.txt
  echo If EasyOCR installation fails, use Python 3.11 and try again.
  pause
  exit /b 1
)

echo Starting MediScan AI backend at http://127.0.0.1:5000
python app.py
pause
