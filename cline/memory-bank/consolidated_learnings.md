# Consolidated Learnings - Cold Email Outreach System

## Technical Learnings

### AI/LLM Integration
1. **Model Fallback Strategy**: Always implement fallback models when using LLM APIs. Rate limits are common and having a smaller, faster model as backup ensures continuity.
2. **JSON Response Handling**: LLMs may return JSON in various formats (code blocks, with prefixes, etc.). Robust parsing with multiple extraction methods is essential.
3. **Token Limits**: Research data and prompts should be truncated to stay within context limits. ~6000 chars for research data works well with Groq models.
4. **Prompt Engineering**: Industry-specific context improves output quality significantly. Asking AI to identify core business first prevents generic responses.

### Email Infrastructure
1. **SMTP Reliability**: Gmail requires app passwords, not regular passwords. Connection timeouts (60s) prevent unexpected closures.
2. **Retry Logic**: Exponential backoff (attempt * 5 seconds) handles temporary failures gracefully.
3. **MIME Structure**: Multi-part emails with both plain text and HTML versions improve deliverability.

### Data Handling
1. **Flexible Column Mapping**: Users may have different column names. Case-insensitive search with multiple fallback names is essential.
2. **Excel vs Sheets**: Both have similar operations but different APIs. Abstraction layer simplifies maintenance.
3. **Status Tracking**: Using status field for workflow state enables retry and recovery.

### Web Development
1. **Async-Sync Bridge**: FastAPI's async WebSocket with threading for synchronous operations requires careful event loop management using `asyncio.run_coroutine_threadsafe()`.
2. **Event Broadcasting**: Queue-based event system decouples processing from UI updates.

## Business Learnings

### Email Outreach
1. **Personalization Matters**: Generic emails get ignored. Company-specific research and identified pain points significantly improve response rates.
2. **Clear CTA**: "15-minute audit" is more actionable than vague meeting requests.
3. **Value-First Approach**: Offering free audit/strategy report builds trust before asking for business.

### Lead Management
1. **Status Workflow**: Clear status progression (new → sent → replied → interested → asset sent) tracks lead journey.
2. **Error Recovery**: Leads with errors should be reprocessable - don't mark them as permanently failed.

## Architecture Learnings

### Modularity
1. **Single Responsibility**: Each module handles one concern (AI, email, data, research).
2. **Factory Pattern**: Client initialization through factory functions enables easy testing and configuration.
3. **Callback Pattern**: Event callbacks decouple processing from presentation.

### Resilience
1. **Graceful Degradation**: If MCP fails, fall back to SDK. If primary model fails, use fallback model.
2. **Comprehensive Logging**: Every critical operation should be logged with context for debugging.

## Configuration Learnings
1. **Environment Variables**: All sensitive data and configuration should be externalized to `.env` files.
2. **Default Values**: Provide sensible defaults (e.g., smtp.gmail.com:587) but allow overrides.
3. **Validation Early**: Validate configuration at startup, not during processing.

## Common Pitfalls Avoided
1. **Hardcoded Credentials**: Never commit API keys or passwords.
2. **Silent Failures**: Always log errors and update status appropriately.
3. **Blocking Operations**: Long-running tasks should be in separate threads.
4. **Assuming Column Names**: Users may have different spreadsheet structures.