@echo off
REM Clean up before GitHub upload

echo Cleaning database...
del /Q scheduler.db 2>nul

echo Cleaning logs...
rmdir /S /Q logs 2>nul
mkdir logs
type nul > logs\.gitkeep

echo Cleaning checkpoints...
rmdir /S /Q checkpoints 2>nul
mkdir checkpoints
type nul > checkpoints\.gitkeep

echo Cleaning test logs...
rmdir /S /Q test_logs 2>nul

echo Cleaning Python cache...
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"

echo.
echo ✅ Cleanup complete!
echo Ready to upload to GitHub.
