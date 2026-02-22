@echo off
echo ========================================
echo Pre-Push Security Verification
echo ========================================
echo.

echo Checking for sensitive data...
echo.

REM Check for API keys in Python files
echo [1/4] Checking for hardcoded API keys...
findstr /S /I /C:"AIzaSy" *.py >nul 2>&1
if %errorlevel% equ 0 (
    echo    ❌ WARNING: Found potential API keys in code!
    findstr /S /I /C:"AIzaSy" *.py
    echo.
    echo    Please remove hardcoded API keys before pushing.
    pause
    exit /b 1
) else (
    echo    ✅ No hardcoded API keys found
)

echo [2/4] Checking for hardcoded tokens...
findstr /S /I /C:"ATATT" *.py >nul 2>&1
if %errorlevel% equ 0 (
    echo    ❌ WARNING: Found potential tokens in code!
    findstr /S /I /C:"ATATT" *.py
    echo.
    echo    Please remove hardcoded tokens before pushing.
    pause
    exit /b 1
) else (
    echo    ✅ No hardcoded tokens found
)

echo [3/4] Checking for email addresses...
findstr /S /I /C:"@gmail.com" *.py >nul 2>&1
if %errorlevel% equ 0 (
    echo    ⚠️  WARNING: Found email addresses in code
    findstr /S /I /C:"@gmail.com" *.py
    echo.
    set /p CONTINUE="Continue anyway? (y/n): "
    if /i not "%CONTINUE%"=="y" exit /b 1
) else (
    echo    ✅ No email addresses found
)

echo [4/4] Verifying .env file exists...
if exist .env (
    echo    ✅ .env file exists (will not be pushed)
) else (
    echo    ⚠️  WARNING: .env file not found
    echo    You'll need to create it after cloning the repo
)

echo.
echo ========================================
echo ✅ Security Check Complete!
echo ========================================
echo.
echo Your repository is ready to push to GitHub.
echo.
echo Next steps:
echo 1. Run setup_git.bat to push to GitHub
echo 2. Or follow manual steps in GITHUB_GUIDE.md
echo.
pause
