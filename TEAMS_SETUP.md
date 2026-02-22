# Microsoft Teams Bot Setup Instructions

## 🚀 Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements_teams.txt
```

### 2. Register Bot in Azure
1. Go to [Azure Portal](https://portal.azure.com)
2. Create "Azure Bot" resource
3. Get **App ID** and **App Password**
4. Set messaging endpoint: `https://your-domain.com/api/messages`

### 3. Configure Bot
Edit `teams_bot.py`:
```python
MICROSOFT_APP_ID = "your-actual-app-id"
MICROSOFT_APP_PASSWORD = "your-actual-app-password"
```

### 4. Deploy Bot
```bash
python teams_bot.py
```

### 5. Create Teams App
1. Edit `teams_manifest.json` with your App ID
2. Zip: `teams_manifest.json` + icon files
3. Upload to Teams: Apps → Upload custom app

## 🎯 How It Works

### User Experience:
1. **Upload Document** → Drag PDF/DOC/DOCX to Teams chat
2. **Bot Processes** → AI enhancement + extraction
3. **Confluence Page** → Automatic creation with content
4. **Notification** → Success message with link

### Bot Flow:
```
Teams Upload → Download File → Your Orchestrator → Confluence Page → Teams Response
```

### Features:
- ✅ **File Support**: PDF, DOC, DOCX
- ✅ **AI Enhancement**: Grammar correction
- ✅ **Content Preservation**: Images, tables, formatting
- ✅ **Auto Upload**: Direct to Confluence
- ✅ **Teams Integration**: Native file upload

## 🔧 Configuration

### Default Settings (modify in `teams_bot.py`):
```python
default_space_key = "DOC"        # Your Confluence space
default_parent_id = None         # Parent page ID (optional)
```

### Confluence Settings:
Your existing configuration in `orchestrator.py` is used automatically.

## 📱 Usage in Teams

### Commands:
- **Upload file** → Automatic processing
- **Type "help"** → Show instructions
- **Any text** → Show welcome message

### Example Interaction:
```
User: [Uploads document.pdf]
Bot: 🔄 Processing document.pdf... This may take a few moments.
Bot: ✅ Success! Document processed and uploaded to Confluence
     🔗 Confluence Page: https://your-confluence.com/...
     📥 Enhanced PDF: enhanced_document.pdf
     • Images extracted: 3
     • Tables found: 2
     • AI enhancement: ✅ Applied
```

## 🌐 Deployment Options

### Local Development:
```bash
python teams_bot.py
# Use ngrok for public URL: ngrok http 3978
```

### Production:
- **Azure App Service**
- **AWS Lambda**
- **Docker Container**
- **Any cloud hosting**

## 🔒 Security Notes

- Store App ID/Password in environment variables
- Use HTTPS for production
- Validate file types and sizes
- Implement rate limiting if needed

## 🐛 Troubleshooting

### Common Issues:
1. **Bot not responding** → Check App ID/Password
2. **File download fails** → Verify Teams permissions
3. **Confluence upload fails** → Check your orchestrator config
4. **Large files timeout** → Implement async processing

### Logs:
Bot logs appear in console when running `python teams_bot.py`