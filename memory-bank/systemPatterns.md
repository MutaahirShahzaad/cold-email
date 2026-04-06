# System Patterns - Cold Email Outreach System

## Architecture Patterns

### 1. Orchestrator Pattern
The `main.py` acts as a central orchestrator that coordinates all subsystems:
- Research module (Tavily)
- AI module (Groq)
- Email module (SMTP)
- Data module (Sheets/Excel)
- Inbox module (IMAP)

```
main.py (Orchestrator)
    ├── research.py → Tavily API
    ├── ai_handler.py → Groq API
    ├── email_handler.py → SMTP Server
    ├── inbox_handler.py → IMAP Server
    └── sheets_handler.py → Google Sheets / Excel
```

### 2. Async-Sync Bridge Pattern
FastAPI's async WebSocket handlers communicate with synchronous processing through:
- `asyncio.Queue` for event broadcasting
- `threading.Thread` for background processing
- `asyncio.run_coroutine_threadsafe()` for cross-thread communication

### 3. Fallback Chain Pattern
Multiple fallback mechanisms ensure resilience:

**AI Model Fallback:**
```
llama-3.3-70b-versatile → llama-3.1-8b-instant
```

**Research Fallback:**
```
Tavily MCP → Tavily SDK → Error message
```

**JSON Parsing Fallback:**
```
Direct parse → Strip code blocks → Extract from text → Return fallback
```

### 4. Factory Pattern
Client initialization follows factory pattern:
- `get_groq_client(api_key)` → Returns Groq client
- `get_sheets_client(credentials_path)` → Returns gspread client

### 5. Callback Pattern
Event-driven updates use callback functions:
- `event_callback` parameter in `main()`
- Events: `log`, `stats`, `progress`, `email_sent`, `finished`

## Design Patterns

### Module Organization
Each module follows single responsibility:
- `ai_handler.py`: AI operations only
- `email_handler.py`: Email sending only
- `research.py`: Company research only
- `sheets_handler.py`: Data persistence only

### Configuration Centralization
All configuration loaded from environment variables at module level:
```python
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
```

### Error Recovery
- Status tracking enables retry: leads with "error" status are reprocessed
- Graceful degradation: partial failures don't stop the entire pipeline
- Logging at every critical step for debugging

## Data Flow Patterns

### Lead Processing Pipeline
```
1. Fetch leads (status = new/pending/error)
2. Research company → research_data
3. Identify faults → faults_and_solutions
4. Generate email → subject + body
5. Send email → success/failure
6. Update status → sent/error
```

### Reply Processing Pipeline
```
1. Filter leads with status = sent/replied
2. Check inbox for replies from these emails
3. Analyze reply body with AI for interest
4. Update status: interested → "reply to send"
```

### Asset Delivery Pipeline
```
1. Filter leads with status = "reply to send"
2. Generate strategy report text
3. Convert to PDF
4. Generate delivery email
5. Send with attachment
6. Update status → "asset sent"
```

## Code Patterns

### JSON Response Handling
Robust parsing with normalization:
```python
def _parse_json_response(response, fallback):
    # Strip code blocks
    # Handle 'json' prefix
    # Extract from text using find()
    # Return fallback on failure
```

### Fault Normalization
Maps hallucinated JSON keys to expected schema:
```python
fault = item.get("fault") or item.get("manual-gap") or item.get("bottleneck")
```

### Column Name Resolution
Case-insensitive column finding with fallbacks:
```python
col_status = find_col(["status", "Status", "Lead Status"])
```

## Anti-Patterns Avoided

1. **No God Classes**: Each module has focused responsibility
2. **No Hardcoded Values**: Configuration via environment variables
3. **No Silent Failures**: Errors are logged with context
4. **No Blocking Operations**: Threading for long-running tasks