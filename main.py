"""
Lead Research & Email Outreach System - Main Orchestrator
Uses Google Gemini for high-speed, high-quality AI outreach.
"""

import os
import sys
import time
import logging
import threading
from datetime import datetime, timedelta
from dotenv import load_dotenv

from research import research_company
from ai_handler import (
    get_groq_client,
    identify_faults_and_solutions,
    generate_email,
    generate_followup_email,
    is_interested,
    generate_asset_email,
    generate_strategy_report,
    create_pdf_report
)
from value_research import generate_value_driven_email
from email_critique import critique_email, fix_email_based_on_critique
from sheets_handler import (
    get_sheets_client,
    fetch_leads,
    fetch_leads_from_excel,
    update_lead_status,
    update_lead_status_excel
)
from email_handler import send_email
from inbox_handler import check_for_replies

# ── Approval workflow globals ──────────────────────────────────────────────────
_email_approval_event = threading.Event()
_email_approval_decision = None
_email_callback = None

def set_email_approval_callback(callback):
    """Set callback for email approval workflow."""
    global _email_callback
    _email_callback = callback

def wait_for_email_approval(email_data, company_name, contact_name):
    """
    Send email preview to UI and wait for user approval.
    Returns True if approved, False if denied (regenerate needed).
    """
    global _email_approval_event, _email_approval_decision
    
    if _email_callback:
        _email_callback({
            "type": "email_preview",
            "company": company_name,
            "contact": contact_name,
            "subject": email_data.get("subject", ""),
            "body": email_data.get("body", ""),
            "message": f"📧 Preview email for {company_name}. Please approve or deny."
        })
    
    # Wait for user decision
    _email_approval_event.clear()
    _email_approval_decision = None
    _email_approval_event.wait()  # Blocks until user clicks Accept or Deny
    
    return _email_approval_decision == "accept"

# ── Logging setup ──────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(levelname)-7s │ %(name)s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("main")

# ── Load environment variables ─────────────────────────────────────────────────
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "")
SENDER_NAME = os.getenv("SENDER_NAME", "")
SENDER_COMPANY = os.getenv("SENDER_COMPANY", "SolHud")
SENDER_PHONE = os.getenv("SENDER_PHONE", "")
SENDER_LINKEDIN = os.getenv("SENDER_LINKEDIN", "https://www.linkedin.com/company/solhud")
GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID", "")
GOOGLE_SHEET_NAME = os.getenv("GOOGLE_SHEET_NAME", "Sheet1")
GOOGLE_CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")

IMAP_SERVER = os.getenv("IMAP_SERVER", "imap.gmail.com")
IMAP_PORT = int(os.getenv("IMAP_PORT", "993"))
FOLLOWUP_INTERVAL_DAYS = int(os.getenv("FOLLOWUP_INTERVAL_DAYS", "3"))
LEAD_DELAY = float(os.getenv("LEAD_DELAY", "1.0"))

def validate_config(data_source_type="sheets", data_source_value=None) -> bool:
    """Check that all required environment variables are set."""
    required = {
        "GROQ_API_KEY": GROQ_API_KEY,
        "SENDER_EMAIL": SENDER_EMAIL,
        "SENDER_PASSWORD": SENDER_PASSWORD,
    }
    
    if data_source_type == "sheets":
        sheet_id = data_source_value or GOOGLE_SHEET_ID
        if not sheet_id:
            logger.error("Missing GOOGLE_SHEET_ID.")
            return False
            
    missing = [k for k, v in required.items() if not v]
    if missing:
        logger.error(f"Missing required environment variables: {', '.join(missing)}")
        return False
    return True

def handle_email_approval():
    """Called when user approves an email."""
    global _email_approval_event, _email_approval_decision
    _email_approval_decision = "accept"
    _email_approval_event.set()

def handle_email_denial():
    """Called when user denies an email."""
    global _email_approval_event, _email_approval_decision
    _email_approval_decision = "deny"
    _email_approval_event.set()

def main(event_callback=None, batch_size=0, data_source_type="sheets", data_source_value=None, mode="value", stop_event=None, require_approval=False):
    """
    Main entry point — orchestrate the full pipeline via Groq.
    """
    sent_count = 0
    error_count = 0
    leads_to_process_ids = [] # Track items in queue
    
    def log_event(message, level="info", type="log"):
        if event_callback:
            event_callback({"message": message, "level": level, "type": type})
        if level == "error":
            logger.error(message)
        elif level == "warning":
            logger.warning(message)
        else:
            logger.info(message)

    def is_stopped():
        if stop_event and stop_event.is_set():
            log_event("⏹️ Stop signal received. Finishing...", "warning")
            return True
        return False

    try:
        log_event("=" * 60)
        log_event(f"  Lead Research System (Groq Edition - Source: {data_source_type.upper()})")
        log_event("=" * 60)

        if not validate_config(data_source_type, data_source_value):
            log_event("Configuration validation failed.", "error")
            return

        # 1. Initialize Groq
        groq_client = get_groq_client(GROQ_API_KEY)
        
        if is_stopped(): return

        # 2. Fetch Leads ──────────────────────────────────────────
        sheets_client = None
        sheet_id = data_source_value or GOOGLE_SHEET_ID
        if data_source_type == "sheets":
            sheets_client = get_sheets_client(GOOGLE_CREDENTIALS_PATH)
            log_event(f"📊 Fetching leads from Google Sheet: {sheet_id}...")
            all_leads = fetch_leads(sheets_client, sheet_id, GOOGLE_SHEET_NAME)
        else:
            log_event(f"📂 Fetching leads from Excel: {data_source_value}...")
            all_leads = fetch_leads_from_excel(data_source_value)

        if not all_leads:
            log_event("No leads found in source.", "warning")
            return
            
        # Log lead status breakdown
        status_counts = {}
        for l in all_leads:
            s = str(l.get("status", "")).strip().lower() or "empty"
            status_counts[s] = status_counts.get(s, 0) + 1
        log_event(f"📊 Lead status breakdown: {status_counts}")

        if is_stopped(): return

        # 3. Check for Replies & Process Interest ──────────────────
        if mode in ("all", "replies"):
            sent_leads = [l for l in all_leads if str(l.get("status", "")).strip().lower() in ("sent", "replied")]
            
            if sent_leads:
                sent_emails = [l.get("email", "") for l in sent_leads if l.get("email")]
                log_event(f"📩 Bulk scanning inbox for {len(sent_emails)} leads (optimized)...")
                
                replies = check_for_replies(IMAP_SERVER, IMAP_PORT, SENDER_EMAIL, SENDER_PASSWORD, sent_emails)
                
                for reply in replies:
                    if is_stopped(): break
                    email_addr = reply["email"]
                    body = reply["body"]
                    
                    log_event(f"🤔 Analyzing lead {email_addr} interest via Groq...")
                    interested = is_interested(groq_client, body)
                    
                    if interested:
                        log_event(f"✅ Interested! Updating status.", "success")
                        # Find lead in all_leads to update status
                        for l in all_leads:
                            if l.get("email") == email_addr:
                                if data_source_type == "sheets":
                                    update_lead_status(sheets_client, sheet_id, GOOGLE_SHEET_NAME, l["row_number"], "reply to send")
                                else:
                                    update_lead_status_excel(data_source_value, l["row_number"], "reply to send")
                                l["status"] = "reply to send"
                    else:
                        log_event(f"ℹ️ Not interested yet.")

        if is_stopped(): return

        # 4. Filter Outreach Queue ──────────────────────────────────
        # ONLY process leads with EMPTY status — skip everything else
        final_queue = []
        skipped_count = 0
        for lead in all_leads:
            status = str(lead.get("status", "")).strip()
            if status == "":
                # Empty status = new lead, process it
                final_queue.append({"type": "outreach", "data": lead})
            else:
                # Any status (sent, error, pending, new, reply to send, etc.) = SKIP
                skipped_count += 1

        if skipped_count > 0:
            log_event(f"⏭️ Skipped {skipped_count} leads (status not empty).")

        if not final_queue:
            log_event("🏁 No tasks in queue.")
            return

        # Apply batch size limit
        if batch_size > 0:
            final_queue = final_queue[:batch_size]
            log_event(f"📉 Batch limit: {len(final_queue)} leads.")

        log_event(f"🚀 Processing {len(final_queue)} task(s)...")
        if event_callback:
            event_callback({"type": "stats", "total": len(final_queue), "sent": 0, "errors": 0})

        # 5. Execution Loop ─────────────────────────────────────────
        for i, task in enumerate(final_queue, 1):
            if is_stopped(): break

            task_type = task["type"]
            lead = task["data"]
            company = lead.get("company_name", lead.get("company", "Company"))
            contact = lead.get("contact_name", lead.get("name", "there"))
            email_addr = lead.get("email", "")
            row = lead.get("row_number", lead.get("row", 0))

            log_event(f"[{i}/{len(final_queue)}] {task_type.upper()}: {company}...")
            if event_callback:
                event_callback({"type": "progress", "current": i, "total": len(final_queue), "company": f"{task_type.upper()}: {company}"})

            try:
                if task_type == "outreach":
                    log_event(f"Value-driven research for {company} (services/products, 10 AI use cases)...")
                    email_data = generate_value_driven_email(
                        company_name=company,
                        contact_name=contact,
                        industry=lead.get("industry", ""),
                        sender_name=SENDER_NAME,
                        sender_company=SENDER_COMPANY,
                        sender_phone=SENDER_PHONE,
                        sender_linkedin=SENDER_LINKEDIN
                    )
                    new_status = "sent"
                    new_count = 1

                elif task_type == "interested":
                    log_event(f"📦 Drafting custom AI strategy report...")
                    # 1. Generate text Roadmap
                    report_text = generate_strategy_report(groq_client, company, lead.get("research_data", ""))
                    
                    # 2. Convert to PDF
                    pdf_filename = f"reports/{company.replace(' ', '_')}_AI_Strategy.pdf"
                    create_pdf_report(pdf_filename, report_text, company)
                    
                    # 3. Generate Email Body
                    email_data = generate_asset_email(
                        groq_client, 
                        company_name=company, 
                        contact_name=contact, 
                        sender_name=SENDER_NAME,
                        sender_company=SENDER_COMPANY,
                        sender_phone=SENDER_PHONE,
                        sender_linkedin=SENDER_LINKEDIN
                    )
                    email_data["attachment"] = pdf_filename
                    new_status = "asset sent"
                    new_count = int(lead.get("followup_count", 0) or 0) + 1

                # Email Approval Workflow: Show preview and wait for user decision
                if require_approval:
                    approved = wait_for_email_approval(email_data, company, contact)
                    if not approved:
                        # User denied - regenerate email
                        log_event(f"🔄 Email denied for {company}. Regenerating...", "warning")
                        
                        # Regenerate with different approach
                        if use_value_approach:
                            email_data = generate_value_driven_email(
                                company_name=company,
                                contact_name=contact,
                                industry=lead.get("industry", ""),
                                sender_name=SENDER_NAME,
                                sender_company=SENDER_COMPANY,
                                sender_phone=SENDER_PHONE,
                                sender_linkedin=SENDER_LINKEDIN
                            )
                        else:
                            email_data = generate_email(
                                groq_client,
                                company_name=company,
                                contact_name=contact,
                                faults_and_solutions=faults,
                                industry=lead.get("industry", ""),
                                sender_name=SENDER_NAME,
                                sender_company=SENDER_COMPANY,
                                sender_phone=SENDER_PHONE,
                                sender_linkedin=SENDER_LINKEDIN,
                                research_data=research_data
                            )
                        
                        # Show regenerated email for approval again
                        approved = wait_for_email_approval(email_data, company, contact)
                        if not approved:
                            log_event(f"❌ Email denied again for {company}. Skipping...", "error")
                            error_count += 1
                            continue
                    
                    log_event(f"✅ Email approved for {company}. Sending now...", "success")

                # Send Email
                subject = email_data.get("subject", "Follow-up")
                body = email_data.get("body", "")
                
                log_event(f"📤 Sending to {email_addr}...")
                attachment = email_data.get("attachment")
                sent = send_email(SMTP_SERVER, SMTP_PORT, SENDER_EMAIL, SENDER_PASSWORD, email_addr, subject, body, attachment_path=attachment)
                
                if sent:
                    today = datetime.now().strftime("%Y-%m-%d")
                    if data_source_type == "sheets":
                        update_lead_status(sheets_client, sheet_id, GOOGLE_SHEET_NAME, row, new_status, subject, today, new_count)
                    else:
                        update_lead_status_excel(data_source_value, row, new_status, subject, today, new_count)
                    log_event(f"✅ Success! Status: {new_status}", "success")
                    sent_count += 1
                    if event_callback:
                        event_callback({
                            "type": "email_sent",
                            "company": company,
                            "recipient": email_addr,
                            "subject": subject,
                            "body": body
                        })
                else:
                    log_event(f"❌ Failed to send email.", "error")
                    error_count += 1

                if event_callback:
                    event_callback({"type": "stats", "total": len(final_queue), "sent": sent_count, "errors": error_count})

                if i < len(final_queue):
                    time.sleep(LEAD_DELAY)

            except Exception as e:
                log_event(f"⚠️ Task error: {e}", "error")
                error_count += 1

    except Exception as e:
        log_event(f"❌ Critical error: {e}", "error")
    finally:
        log_event("=" * 60)
        log_event(f"  FINISHED — Sent: {sent_count} | Errors: {error_count}")
        log_event("=" * 60)
        if event_callback:
            event_callback({"type": "finished", "sent": sent_count, "errors": error_count, "total": len(final_queue)})

if __name__ == "__main__":
    main()
