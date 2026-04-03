# Technical Context - Cold Email Outreach System

## Technology Stack

### Backend Framework
- **Python 3.x**: Core language
- **FastAPI**: Modern async web framework with WebSocket support
- **Uvicorn**: ASGI server for production deployment

### AI/ML Integration
- **Groq API**: High-speed LLM inference
  - Primary Model: `llama-3.3-70b-versatile` (high quality)
  - Fallback Model: `llama-3.1-8b-instant` (rate limit fallback)
- **Tavily API**: AI-powered search for company research
  - MCP (Model Context Protocol) support via `mcp_clients.py`

### Data Handling
- **gspread**: Google Sheets API wrapper
- **google-oauth2**: Service account authentication
- **pandas**: Excel/CSV data processing
- **openpyxl**: Excel file operations

### Email Infrastructure
- **smtplib**: Email sending via SMTP (Gmail)
- **imaplib**: Inbox monitoring for replies
- **MIME**: Multi-part emails with attachments

### PDF Generation
- **fpdf2**: Professional PDF report creation
- Custom `StrategyPDF` class with headers/footers

### Frontend
- **HTML/CSS/JavaScript**: Single-page dashboard
- **WebSocket**: Real-time bidirectional communication
- **Jinja2**: Template rendering

## Project Structure
```
cold email/
├── main.py              # Main orchestrator
├── ai_handler.py        # Groq AI integration
├── research.py          # Tavily research module
├── email_handler.py     # SMTP email sending
├── inbox_handler.py     # IMAP reply detection
├── sheets_handler.py    # Google Sheets & Excel ops
├── app.py               # FastAPI web server
├── config_handler.py    # Source configuration
├── mcp_clients.py       # MCP protocol clients
├── mcp_server.py        # MCP server implementation
├── credentials.json     # Google service account
├── sources_config.json  # Saved data sources
├── .env                 # Environment variables
├── requirements.txt     # Python dependencies
├── templates/
│   └── index.html       # Web dashboard
├── reports/             # Generated PDF reports
└── uploads/             # Uploaded Excel files
```

## API Endpoints

### REST Endpoints
- `GET /`: Dashboard HTML
- `POST /api/upload-excel`: Upload Excel file
- `GET /api/mcp-status`: Check MCP configuration

### WebSocket Commands
- `start`: Begin processing (params: batch_size, mode)
- `stop`: Stop current processing
- `add_sheet`: Add Google Sheet source (params: url)
- `remove_source`: Remove data source
- `select_source`: Set active data source

## Dependencies (requirements.txt)
```
groq>=0.4.0
tavily-python>=0.3.0
gspread>=5.12.0
google-auth>=2.23.0
pandas>=2.0.0
openpyxl>=3.1.0
fpdf2>=2.7.0
fastapi>=0.104.0
uvicorn>=0.24.0
python-dotenv>=1.0.0
python-multipart>=0.0.6
mcp>=1.0.0
```

## Authentication & Security
- **Google Service Account**: JSON credentials for Sheets API
- **App Passwords**: Gmail SMTP/IMAP authentication
- **API Keys**: Stored in `.env` file (not committed)
- **Environment Variables**: Loaded via `python-dotenv`

## Error Handling
- **Retry Logic**: 3 retries with exponential backoff for SMTP
- **Model Fallback**: Automatic switch to smaller model on rate limits
- **Graceful Degradation**: Fallback to SDK if MCP fails
- **JSON Parsing**: Robust extraction with multiple fallback methods

## Logging
- Format: `HH:MM:SS │ LEVEL   │ module │ message`
- Console output for real-time monitoring
- Per-module loggers for granular control