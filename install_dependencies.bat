@echo off
echo ========================================
echo Installing Dependencies for Partituri Colorate
echo ========================================
echo.

echo Upgrading pip...
python -m pip install --upgrade pip
echo.

echo Installing required packages...
pip install -r requirements.txt
echo.

echo ========================================
echo Installation complete!
echo ========================================
pause
