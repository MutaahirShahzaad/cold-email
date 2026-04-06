# Product Context - Cold Email Outreach System

## Product Vision
An intelligent B2B outreach automation platform that researches potential clients, identifies their business pain points, and generates personalized cold emails with AI-powered solutions - all managed through a real-time web dashboard.

## Problem Statement
B2B sales teams spend significant time on:
- Manual research of potential clients
- Crafting personalized outreach emails
- Tracking follow-ups and responses
- Managing lead status across spreadsheets

This system automates the entire workflow, allowing sales teams to focus on closing deals rather than administrative tasks.

## Solution Architecture

### Core Workflow
1. **Lead Ingestion**: Upload leads via Google Sheets or Excel files
2. **Research Phase**: Tavily API searches for company information
3. **Analysis Phase**: Groq AI identifies business bottlenecks and proposes solutions
4. **Email Generation**: AI creates personalized outreach emails
5. **Delivery**: SMTP sends emails with optional PDF attachments
6. **Response Handling**: IMAP monitors for replies, AI detects interest
7. **Asset Delivery**: Interested leads receive custom PDF strategy reports

### User Interface
- Web-based dashboard (FastAPI + WebSocket)
- Real-time progress updates
- Source management (add/remove sheets, upload Excel)
- Batch processing controls
- Start/Stop functionality

## Key Components

### Sender Configuration
- Name: (Configured via SENDER_NAME env variable)
- Company: SolHud
- Phone: (Configured via SENDER_PHONE env variable)
- LinkedIn: https://www.linkedin.com/company/solhud

### Email Templates
1. **Initial Outreach**: Personalized with company research, identified gaps, and industry-specific examples
2. **Follow-up**: Brief nudges reminding about the audit offer
3. **Asset Delivery**: Email with attached PDF strategy report

### Lead Status Flow
```
New/Pending → Sent → Replied → Interested → Asset Sent
                ↓
              Error (retry eligible)
```

## Integration Points
- **Groq API**: AI inference for fault identification and email generation
- **Tavily API**: Company research with MCP support
- **Google Sheets API**: Lead data management
- **SMTP/IMAP**: Email delivery and reply detection
- **FastAPI WebSocket**: Real-time dashboard updates

## Configuration (Environment Variables)
- `GROQ_API_KEY`: AI model access
- `TAVILY_API_KEY`: Research API
- `SENDER_EMAIL` / `SENDER_PASSWORD`: SMTP credentials
- `GOOGLE_SHEET_ID`: Default sheet source
- `GOOGLE_CREDENTIALS_PATH`: Service account JSON
- `IMAP_SERVER` / `IMAP_PORT`: Email inbox access
- `FOLLOWUP_INTERVAL_DAYS`: Follow-up timing
- `LEAD_DELAY`: Delay between processing leads