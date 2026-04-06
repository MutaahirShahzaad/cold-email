# Changelog - Cold Email Outreach System

All notable changes to this project will be documented in this file.

## [1.0.1] - 2026-04-05

### Changed
- Updated memory bank with comprehensive documentation
- Added Recent Events tracking (last 10 events) in activeContext.md
- Reviewed all memory bank files for accuracy
- **Rebranded from Nexlab to SolHud**
  - Updated company name to SolHud in all files
  - Changed LinkedIn link to https://www.linkedin.com/company/solhud
  - Removed hardcoded sender name and phone number
  - Updated PDF header/footer to SolHud branding
  - Sender details now configurable via environment variables

### Documentation
- Full memory bank review and update
- Verified all files reflect current system state

## [1.0.0] - 2026-04-03

### Added
- Initial release of Cold Email Outreach System
- **Core Pipeline**
  - Main orchestrator (`main.py`) for lead processing
  - AI-powered company research via Tavily API
  - Groq AI integration for fault identification
  - Personalized email generation
  - SMTP email sending with retry logic
  - IMAP inbox monitoring for replies
  - Interest detection from email responses

- **Data Sources**
  - Google Sheets integration via gspread
  - Excel file upload and processing
  - CSV file support
  - Flexible column name mapping

- **AI Features**
  - Fault/gap identification for target companies
  - Industry-specific solution proposals
  - Personalized email content generation
  - Follow-up email automation
  - PDF strategy report generation
  - Urdu language support for interest detection ("Bilkul", "Zaroor", "Haan")

- **Web Dashboard**
  - FastAPI server with WebSocket support
  - Real-time progress updates
  - Source management (add/remove sheets, upload Excel)
  - Batch processing controls
  - Start/Stop functionality
  - Live event broadcasting

- **Infrastructure**
  - Environment-based configuration
  - Model fallback (70B → 8B on rate limits)
  - Research fallback (MCP → SDK)
  - Robust JSON parsing
  - Professional PDF generation with fpdf2

### Technical Details
- Primary AI Model: llama-3.3-70b-versatile
- Fallback AI Model: llama-3.1-8b-instant
- Research Provider: Tavily (MCP + SDK)
- Email Provider: Gmail SMTP/IMAP
- Web Framework: FastAPI + Uvicorn
- PDF Engine: fpdf2

## [0.9.0] - Pre-release

### Added
- Basic email generation
- Simple lead processing
- Initial Google Sheets support

---

## Version Naming Convention
- Major: Breaking changes or major feature additions
- Minor: New features, backwards compatible
- Patch: Bug fixes, minor improvements