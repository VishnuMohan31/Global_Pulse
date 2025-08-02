@echo off
echo 🚀 Starting Authentication API...
echo ================================

echo.
echo 📋 Checking requirements...
python -c "import flask, flask_sqlalchemy, jwt, pymysql, werkzeug, dotenv, flask_cors" 2>nul
if errorlevel 1 (
    echo ❌ Missing requirements. Installing...
    pip install -r requirements.txt
    pip install mysql-connector-python
    echo ✅ Requirements installed
) else (
    echo ✅ Requirements already installed
)

echo.
echo 🗄️  Starting MySQL Authentication API...
python run.py

pause