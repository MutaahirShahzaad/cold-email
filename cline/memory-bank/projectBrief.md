# Cold Email Outreach System - Project Brief

## Overview
An automated B2B lead research and email outreach system that uses AI to identify business inefficiencies and generate personalized cold emails for potential clients.

## Core Purpose
- Automate lead research using Tavily search API
- Identify operational bottlenecks in target companies using Groq AI (Llama models)
- Generate personalized cold emails with AI-generated solutions
- Track and manage lead status via Google Sheets or Excel files
- Handle email replies and send follow-up communications
- Generate PDF strategy reports for interested leads

## Key Features
1. **Multi-source Lead Management**: Supports Google Sheets and Excel file uploads
2. **AI-Powered Research**: Uses Tavily API for company research
3. **Smart Email Generation**: Creates personalized emails using Groq AI
4. **Automated Follow-ups**: Tracks and sends follow-up emails
5. **Reply Detection**: Monitors inbox for responses and detects interest
6. **PDF Report Generation**: Creates professional strategy documents
7. **Web Dashboard**: Real-time WebSocket-based UI for monitoring

## Target Users
- B2B sales teams
- Business development professionals
- Marketing agencies
- AI/Automation service providers (Nexlab)

## Success Metrics
- Email open rates
- Response rates
- Lead conversion to "interested" status
- Successful delivery of strategy reports

## Project Scope
- Backend: Python with FastAPI
- AI: Groq API (Llama-3.3-70b-versatile, Llama-3.1-8b-instant)
- Research: Tavily API with MCP support
- Email: SMTP (Gmail)
- Data: Google Sheets API, Excel/Pandas
- Frontend: HTML/JavaScript with WebSocket