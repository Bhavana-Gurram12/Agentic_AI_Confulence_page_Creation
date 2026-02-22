# 🤖 Agentic AI Document Orchestrator

An intelligent multi-agent system that transforms PDF documents into enhanced Confluence pages using AI-powered processing.

## 🌟 Features

- **Multi-Agent Architecture**: Coordinates three specialized AI agents
  - Agent 1: Document Processor (PDF enhancement)
  - Agent 2: Document Comparator (Quality validation)
  - Agent 3: Confluence Creator (Cloud publishing)
- **Web Interface**: Modern, responsive UI for easy document upload
- **Real-time Processing**: Server-Sent Events (SSE) for live progress updates
- **Autonomous Mode**: Fully automated processing with intelligent decision-making
- **Confluence Integration**: Direct publishing to Atlassian Confluence

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Confluence account with API access
- Google Gemini API key

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd confulence
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure Confluence credentials in `orchestrator.py`:
```python
CONFLUENCE_BASE_URL = "your-confluence-url"
CONFLUENCE_EMAIL = "your-email"
CONFLUENCE_API_TOKEN = "your-api-token"
```

4. Run the application:
```bash
python app.py
```

5. Open your browser to `http://localhost:5000`

## 📁 Project Structure

```
confulence/
├── app.py                          # Flask web application
├── orchestrator.py                 # Multi-agent orchestrator
├── agent_document_processor.py     # Agent 1: PDF processing
├── agent_document_comparator.py    # Agent 2: Quality validation
├── agent_confluence_creator.py     # Agent 3: Confluence publishing
├── index.html                      # Web interface
├── script.js                       # Frontend logic
├── style.css                       # Styling
├── requirements.txt                # Python dependencies
└── uploads/                        # Temporary upload directory
```

## 🎯 Usage

### Web Interface

1. Open the web application
2. Select a Confluence space
3. (Optional) Choose a parent page
4. Upload your PDF document
5. Watch real-time processing updates
6. Access your published Confluence page

### Autonomous Mode

```python
from orchestrator import AgenticOrchestrator

orchestrator = AgenticOrchestrator()
confluence_url = orchestrator.autonomous_process("document.pdf")
```

## 🔧 Configuration

### Environment Variables (Recommended)

For production, use environment variables instead of hardcoding credentials:

```bash
export CONFLUENCE_BASE_URL="your-url"
export CONFLUENCE_EMAIL="your-email"
export CONFLUENCE_API_TOKEN="your-token"
export GEMINI_API_KEY="your-gemini-key"
```

## 📦 Dependencies

- Flask - Web framework
- Flask-CORS - Cross-origin resource sharing
- requests - HTTP library
- google-generativeai - Google Gemini AI
- pdfplumber - PDF text extraction
- pypdf - PDF manipulation
- Pillow - Image processing
- reportlab - PDF generation

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Google Gemini AI for document enhancement
- Atlassian Confluence for document management
- Flask community for the excellent web framework
