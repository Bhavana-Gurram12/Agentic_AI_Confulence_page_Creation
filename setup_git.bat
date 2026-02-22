@echo off
echo ========================================
echo Git Repository Setup Script
echo ========================================
echo.

REM Check if git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Git is not installed or not in PATH
    echo Please install Git from https://git-scm.com/
    pause
    exit /b 1
)

echo Step 1: Initializing Git repository...
git init
echo.

echo Step 2: Adding all files...
git add .
echo.

echo Step 3: Creating initial commit...
git commit -m "Initial commit: Agentic AI Document Orchestrator"
echo.

echo Step 4: Setting up remote repository...
echo Please enter your GitHub repository URL (e.g., https://github.com/username/repo.git):
set /p REPO_URL="> "

if "%REPO_URL%"=="" (
    echo ERROR: No repository URL provided
    pause
    exit /b 1
)

git remote add origin %REPO_URL%
echo.

echo Step 5: Pushing to GitHub...
git branch -M main
git push -u origin main
echo.

echo ========================================
echo SUCCESS! Repository pushed to GitHub
echo ========================================
echo.
echo Your repository is now available at:
echo %REPO_URL%
echo.
pause
