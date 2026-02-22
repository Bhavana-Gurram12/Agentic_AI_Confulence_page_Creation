# 🔒 SECURITY CHECKLIST - READ BEFORE PUSHING TO GITHUB

## ⚠️ CRITICAL: Remove Sensitive Data

Before pushing to GitHub, you MUST remove or replace the following sensitive information:

### 1. Confluence Credentials (orchestrator.py)
Currently contains:
- ❌ CONFLUENCE_BASE_URL
- ❌ CONFLUENCE_EMAIL  
- ❌ CONFLUENCE_API_TOKEN

**ACTION REQUIRED:**
Replace with environment variables or placeholder text:
```python
CONFLUENCE_BASE_URL = os.getenv("CONFLUENCE_BASE_URL", "https://your-domain.atlassian.net")
CONFLUENCE_EMAIL = os.getenv("CONFLUENCE_EMAIL", "your-email@example.com")
CONFLUENCE_API_TOKEN = os.getenv("CONFLUENCE_API_TOKEN", "your-api-token-here")
```

### 2. API Keys
Check all files for:
- Google Gemini API keys
- Any other API tokens or secrets

### 3. Personal Information
- Email addresses
- Domain names
- User-specific paths

## ✅ Files Already Protected by .gitignore

The following are automatically excluded:
- ✅ uploads/ directory (contains uploaded PDFs)
- ✅ *.pdf files (all PDF documents)
- ✅ enhanced_*.pdf files
- ✅ .env files (for environment variables)
- ✅ __pycache__/ and *.pyc files

## 📝 Recommended Steps

1. **Create a .env file** (already in .gitignore):
   ```
   CONFLUENCE_BASE_URL=your-url
   CONFLUENCE_EMAIL=your-email
   CONFLUENCE_API_TOKEN=your-token
   GEMINI_API_KEY=your-key
   ```

2. **Update orchestrator.py** to use environment variables

3. **Review all Python files** for hardcoded credentials

4. **Test locally** before pushing

5. **Use GitHub Secrets** for CI/CD if needed

## 🚨 If You Already Pushed Sensitive Data

If you accidentally pushed credentials:
1. **Immediately revoke** all exposed API tokens
2. **Generate new credentials**
3. Use `git filter-branch` or BFG Repo-Cleaner to remove from history
4. Force push the cleaned repository

## 📚 Resources

- [GitHub: Removing sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
- [Atlassian: API token management](https://id.atlassian.com/manage-profile/security/api-tokens)
