"""
Inbox Handler Module - Performance Edition
Handles IMAP connections to check for replies from leads in bulk.
Optimized to fetch headers and match in memory instead of O(N*M) lookups.
"""

import imaplib
import email
from email.message import Message
from email.header import decode_header
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

def check_for_replies(imap_server: str, imap_port: int, user_email: str, password: str, lead_emails: List[str], max_emails: int = 500) -> List[Dict]:
    """
    Connects to the inbox via IMAP and checks for replies using a high-performance bulk fetch.
    Instead of searching for every lead individually, it fetches the last `max_emails` 
    and matches them against the `lead_emails` list in memory.
    """
    replies = []
    if not lead_emails:
        return []

    # Uniquify and lowercase lead list for O(1) lookups
    lead_set = {str(e).strip().lower() for e in lead_emails if str(e).strip()}
    
    try:
        mail = imaplib.IMAP4_SSL(imap_server, imap_port)
        mail.login(user_email, password)
        
        # Priority mapping of folders (Gmail specific)
        # Note: "[Gmail]/All Mail" can be massive, so we check INBOX first.
        folders = ["INBOX", '"[Gmail]/All Mail"']
        
        for folder in folders:
            # Skip if we've already found many replies or if we want to be safe
            try:
                res, _ = mail.select(folder, readonly=True) # Read-only for safety
                if res != "OK": continue
                
                logger.info(f"📁 Scanning Folder: {folder} for matches...")
                
                # Fetch UIDs of the last matches
                status, messages = mail.search(None, "ALL")
                if status != "OK" or not messages[0]:
                    continue

                msg_ids = messages[0].split()
                # Only look at the latest 'max_emails'
                target_ids = msg_ids[-max_emails:]
                
                if not target_ids:
                    continue

                logger.info(f"📊 Analyzing {len(target_ids)} recent headers in {folder}...")

                # Fetch Headers (From, Subject, Message-ID) in bulk
                # Using FETCH for just headers is VERY fast compared to full search
                ids_str = ",".join([mid.decode() for mid in target_ids])
                res, data = mail.fetch(ids_str, "(BODY[HEADER.FIELDS (FROM SUBJECT DATE)])")
                
                if res != "OK": continue

                # Map to store which leads replied
                matches = {}

                for response_part in data:
                    if isinstance(response_part, tuple):
                        header_msg = email.message_from_bytes(response_part[1])
                        from_raw = header_msg.get("From", "")
                        
                        # Extract the actual email from "Name <email@domain.com>"
                        from_email = None
                        if "<" in from_raw and ">" in from_raw:
                            from_email = from_raw.split("<")[-1].split(">")[0].strip().lower()
                        else:
                            from_email = from_raw.strip().lower()
                        
                        if from_email in lead_set:
                            # Found a potential match, now we need the full body for interest detection
                            # Get the ID (stored in the first part of the tuple as 'ID (BODY[HEADER...])')
                            try:
                                msg_id_in_folder = response_part[0].decode().split()[0]
                                matches[from_email] = msg_id_in_folder
                            except:
                                pass

                # Finally, fetch the full bodies only for the ACTUAL matches
                for matched_email, msg_id in matches.items():
                    # Skip if we already got this reply in a previous folder
                    if matched_email in [r['email'] for r in replies]:
                        continue

                    logger.info(f"✅ Found match! Fetching body for {matched_email}...")
                    res, full_data = mail.fetch(msg_id, "(RFC822)")
                    for response_part in full_data:
                        if isinstance(response_part, tuple):
                            msg = email.message_from_bytes(response_part[1])
                            body = _extract_body(msg)
                            if body:
                                replies.append({"email": matched_email, "body": body})
                                logger.info(f"📩 Retrieved reply from {matched_email}")

            except Exception as folder_err:
                logger.debug(f"Folder {folder} skipping: {folder_err}")
                continue
        
        mail.logout()
        
    except Exception as e:
        logger.error(f"Error checking inbox in bulk: {e}")
        
    return replies

def _extract_body(msg: Message) -> str:
    """Helper to extract plain text body from a message."""
    body = ""
    try:
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    content = part.get_payload(decode=True)
                    if content:
                        body = content.decode(errors='ignore')
                        break
        else:
            content = msg.get_payload(decode=True)
            if content:
                body = content.decode(errors='ignore')
    except Exception as e:
        logger.error(f"Body extraction error: {e}")
    return body
