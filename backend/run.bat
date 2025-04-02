@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ============================================
echo   أوامر تشغيل خادم QMS (Backend)
echo ============================================
echo.
echo  إعداد أول مرة:
echo    python -m venv .venv
echo    .venv\Scripts\activate
echo    pip install -r requirements.txt
echo    python -m app.seed
echo.
echo  تشغيل الخادم:
echo    uvicorn app.main:app --reload --workers 1 --host 0.0.0.0 --port 8000
echo.
echo  التوثيق: http://127.0.0.1:8000/docs
echo ============================================
echo.

if not exist ".venv\Scripts\activate.bat" (
    echo [1/2] إنشاء البيئة الافتراضية وتثبيت المتطلبات...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call .venv\Scripts\activate.bat
)

echo [2/2] تشغيل الخادم...
uvicorn app.main:app --reload --workers 1 --host 0.0.0.0 --port 8000
