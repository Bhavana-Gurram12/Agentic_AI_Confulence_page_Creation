# 📤 GitHub Push Guide

## Quick Start (Automated)

Simply run the setup script:
```bash
setup_git.bat
```

## Manual Setup (Step-by-Step)

### 1. Create GitHub Repository

1. Go to [GitHub](https://github.com)
2. Click "New repository"
3. Name it (e.g., "agentic-document-orchestrator")
4. Choose Public or Private
5. **DO NOT** initialize with README (we already have one)
6. Click "Create repository"

### 2. Initialize Local Git Repository

Open Command Prompt in your project folder and run:

```bash
git init
```

### 3. Add All Files

```bash
git add .
```

This will add all files except those in .gitignore

### 4. Create Initial Commit

```bash
git commit -m "Initial commit: Agentic AI Document Orchestrator"
```

### 5. Connect to GitHub

Replace `YOUR_USERNAME` and `YOUR_REPO` with your actual values:

```bash
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
```

### 6. Push to GitHub

```bash
git branch -M main
git push -u origin main
```

## 🔐 Before Pushing - Security Checklist

- [ ] Read SECURITY_CHECKLIST.md
- [ ] Removed all API tokens from code
- [ ] Created .env file with credentials (not committed)
- [ ] Updated orchestrator.py to use environment variables
- [ ] Verified .gitignore is working
- [ ] No PDF files will be pushed
- [ ] No uploads/ directory will be pushed

## 📝 What Will Be Pushed

✅ Source code files (.py)
✅ Web interface files (.html, .js, .css)
✅ Documentation (README.md, etc.)
✅ Configuration files (requirements.txt)
✅ .gitignore file

❌ PDF files
❌ uploads/ directory
❌ .env file
❌ __pycache__/
❌ Enhanced PDFs

## 🔄 Future Updates

After making changes, push updates with:

```bash
git add .
git commit -m "Description of your changes"
git push
```

## 🆘 Troubleshooting

### "Git is not recognized"
Install Git from https://git-scm.com/

### "Permission denied"
Use HTTPS URL or set up SSH keys

### "Repository already exists"
```bash
git remote remove origin
git remote add origin YOUR_NEW_URL
```

### "Failed to push"
```bash
git pull origin main --rebase
git push
```

## 📚 Additional Resources

- [GitHub Docs](https://docs.github.com/)
- [Git Basics](https://git-scm.com/book/en/v2/Getting-Started-Git-Basics)
- [GitHub Desktop](https://desktop.github.com/) - GUI alternative
