"""
Google Sheets Handler Module
Fetches lead data and updates row status using gspread + service account auth.
"""

import re
import os
import logging
import gspread
import pandas as pd
from google.oauth2.service_account import Credentials

logger = logging.getLogger(__name__)

def safe_int(val):
    try:
        if not val: return 0
        return int(float(str(val).strip()))
    except:
        return 0

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def get_sheets_client(credentials_path: str) -> gspread.Client:
    """
    Authenticate with Google using a service account and return a gspread client.

    Args:
        credentials_path: Path to the service account credentials JSON file.

    Returns:
        Authenticated gspread client.
    """
    creds = Credentials.from_service_account_file(credentials_path, scopes=SCOPES)
    client = gspread.authorize(creds)
    logger.info("Google Sheets client authenticated successfully.")
    return client


def fetch_leads(client: gspread.Client, sheet_id: str, sheet_name: str = "Sheet1") -> list[dict]:
    """
    Fetch all lead rows from a Google Sheet robustly.
    Uses get_all_values() and manual mapping to avoid DuplicateHeaderError.
    """
    try:
        spreadsheet = client.open_by_key(sheet_id)
        
        # Try specific worksheet, otherwise fallback to the first one
        try:
            worksheet = spreadsheet.worksheet(sheet_name)
        except gspread.exceptions.WorksheetNotFound:
            logger.warning(f"Worksheet '{sheet_name}' not found. Falling back to the first available tab.")
            worksheet = spreadsheet.get_worksheet(0)
            if not worksheet:
                logger.error("No worksheets found in the spreadsheet.")
                return []

        # Get all raw values
        all_values = worksheet.get_all_values()
        if not all_values:
            logger.warning("Worksheet is empty.")
            return []

        headers = [str(h).strip() for h in all_values[0]]
        leads = []
        
        # Start from second row
        for idx, row in enumerate(all_values[1:], start=2):
            # Create a dict-like record manually
            record = {}
            for i, h in enumerate(headers):
                if i < len(row):
                    val = row[i]
                    if h: # Only map if header is not empty
                        record[h] = val
                    else:
                        # Handle empty headers if needed (though we mostly care about status/email)
                        record[f"_col_{i+1}"] = val

            status = str(record.get("status", record.get("Status", ""))).strip().lower()
            last_contact = str(record.get("Last Contact Date", "")).strip()
            followup_count = record.get("Follow-up Count", 0)
            
            # Robust industry detection
            raw_industry = ""
            for key in ["CLIENT INDUSTRY", "Industry", "industry", "sector", "Lead Industry"]:
                if key in record and record[key]:
                    raw_industry = str(record[key]).strip()
                    break
            
            leads.append({
                "row_number": idx,
                "company_name": str(record.get("COMPANY NAME", record.get("Company", record.get("company name", "")))).strip(),
                "first_name": str(record.get("FIRST NAME", record.get("First Name", ""))).strip(),
                "contact_name": str(record.get("CONTACT NAME", record.get("Name", record.get("CLIENT NAME", "")))).strip(),
                "email": str(record.get("EMAIL", record.get("Email", record.get("CLIENT EMAIL", "")))).strip(),
                "industry": raw_industry,
                "status": status,
                "last_contact": last_contact,
                "followup_count": safe_int(record.get("FOLLOWUP COUNT", record.get("count", record.get("Count", record.get("Follow-up Count", 0)))))
            })

        logger.info(f"Fetched {len(all_values)-1} total leads (robust mode).")
        return leads

    except Exception as e:
        logger.error(f"Failed to fetch leads from Google Sheets: {e}")
        return []


def update_lead_status(client: gspread.Client, sheet_id: str, sheet_name: str, row_number: int, status: str, email_subject: str = "", last_contact: str = "", followup_count: int = None):
    """
    Update row details dynamically by finding column indices from headers.
    """
    try:
        spreadsheet = client.open_by_key(sheet_id)
        worksheet = spreadsheet.worksheet(sheet_name)
        headers = worksheet.row_values(1)
        
        # Helper to find column index (1-based)
        def get_col(name):
            try:
                # Case-insensitive search
                return next(i for i, h in enumerate(headers, 1) if h.strip().lower() == name.lower())
            except StopIteration:
                return None

        # Map current headers with fallback variations
        def find_best_col(options):
            for opt in options:
                idx = get_col(opt)
                if idx: return idx, opt
            return None, None

        col_status, found_status = find_best_col(["status", "Status", "lead status"])
        col_subject, found_subject = find_best_col(["Subject", "Subject Line", "Email Subject"])
        col_date, found_date = find_best_col(["Last Contact Date", "Date", "Last Contact"])
        col_count, found_count = find_best_col(["Follow-up Count", "Count", "Followup Count", "sent_count"])

        logger.info(f"Update Mapping: status({found_status}), subject({found_subject}), date({found_date}), count({found_count})")

        # Perform updates if columns found
        if not col_status:
            logger.warning(f"Column 'status' not found in headers: {headers}")
        
        if col_status:
            worksheet.update_cell(row_number, col_status, status)
            logger.info(f"Updated status to '{status}' in col {col_status}")
        
        if email_subject and col_subject:
            worksheet.update_cell(row_number, col_subject, email_subject)
            logger.info(f"Updated subject in col {col_subject}")
            
        if last_contact and col_date:
            worksheet.update_cell(row_number, col_date, last_contact)
            logger.info(f"Updated date to '{last_contact}' in col {col_date}")
            
        if followup_count is not None and col_count:
            worksheet.update_cell(row_number, col_count, followup_count)
            logger.info(f"Updated count to {followup_count} in col {col_count}")

        logger.info(f"Row {row_number} update process finished.")

    except Exception as e:
        logger.error(f"Failed to update row {row_number} in Google Sheets: {e}")


def extract_sheet_id(url: str) -> str:
    """
    Extract the Google Spreadsheet ID from a URL.
    """
    match = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", url)
    if match:
        return match.group(1)
    return url  # Fallback: assume it's already an ID


def fetch_leads_from_excel(file_path: str) -> list[dict]:
    """
    Fetch leads from an Excel file (.xlsx or .csv) and map them to the 
    standard format used in main.py.
    """
    try:
        if not os.path.exists(file_path):
            logger.error(f"Excel file not found: {file_path}")
            return []

        # Read the file
        if file_path.endswith(".csv"):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)

        # Standardize column names (strip and case-insensitive)
        df.columns = [str(c).strip() for c in df.columns]
        
        # Helper to find column by name (case-insensitive)
        def find_col(possible_names):
            for name in possible_names:
                for col in df.columns:
                    if col.lower() == name.lower():
                        return col
            return None

        col_company = find_col(["company name", "company", "Company"])
        col_contact = find_col(["CLIENT NAME", "contact name", "Contact"])
        col_email = find_col(["CLIENT EMAIL", "email", "Email"])
        col_industry = find_col(["CLIENT INDUSTRY", "industry", "Industry"])
        col_status = find_col(["status", "Status"])
        col_date = find_col(["Last Contact Date", "Date"])
        col_count = find_col(["Follow-up Count", "Count"])

        leads = []
        for i, row in df.iterrows():
            leads.append({
                "row_number": i + 2, # matching sheet 1-based index + header
                "company_name": str(row.get(col_company, "")).strip() if col_company else "",
                "contact_name": str(row.get(col_contact, "")).strip() if col_contact else "",
                "email": str(row.get(col_email, "")).strip() if col_email else "",
                "industry": str(row.get(col_industry, "")).strip() if col_industry else "",
                "status": str(row.get(col_status, "")).strip().lower() if col_status else "",
                "last_contact": str(row.get(col_date, "")).strip() if col_date else "",
                "followup_count": int(row.get(col_count, 0)) if col_count and pd.notnull(row.get(col_count)) else 0
            })

        logger.info(f"Extracted {len(leads)} leads from Excel file.")
        return leads

    except Exception as e:
        logger.error(f"Failed to read Excel file '{file_path}': {e}")
        return []
def update_lead_status_excel(file_path: str, row_number: int, status: str, email_subject: str = "", last_contact: str = "", followup_count: int = None):
    """
    Update a row in an Excel or CSV file.
    row_number is 1-based (from fetch_leads_from_excel)
    """
    try:
        logger.info(f"💾 Attempting to update Excel: {file_path} (Row {row_number})")
        if not os.path.exists(file_path):
            logger.error(f"❌ Excel file not found for update: {file_path}")
            return

        if file_path.endswith(".csv"):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)

        # Standardize columns
        df.columns = [str(c).strip() for c in df.columns]

        def find_col(possible_names):
            for name in possible_names:
                for col in df.columns:
                    if col.lower() == name.lower():
                        return col
            return None

        col_status = find_col(["status", "Status", "Lead Status"])
        col_subject = find_col(["Subject", "Subject Line", "Email Subject"])
        col_date = find_col(["Last Contact Date", "Date", "Last Contact", "date"])
        col_count = find_col(["Follow-up Count", "Count", "Followup Count", "sent_count"])

        # Auto-create columns if missing
        if not col_status:
            df["status"] = ""
            col_status = "status"
        if not col_subject:
            df["Subject"] = ""
            col_subject = "Subject"
        if not col_date:
            df["Last Contact Date"] = ""
            col_date = "Last Contact Date"
        if not col_count:
            df["Follow-up Count"] = 0
            col_count = "Follow-up Count"

        # Ensure string columns are object dtype to prevent float64 assignment errors
        for col in [col_status, col_subject, col_date]:
            if col and col in df.columns:
                df[col] = df[col].astype(object)

        # row_number 2 in df corresponds to index 0 (if header is row 1)
        idx = row_number - 2
        
        if 0 <= idx < len(df):
            df.at[idx, col_status] = status
            if email_subject:
                df.at[idx, col_subject] = email_subject
            if last_contact:
                df.at[idx, col_date] = last_contact
            if followup_count is not None:
                df.at[idx, col_count] = followup_count

            # Save back
            if file_path.endswith(".csv"):
                df.to_csv(file_path, index=False)
            else:
                df.to_excel(file_path, index=False)
            logger.info(f"Excel row {row_number} updated with {status} successfully.")
        else:
            logger.error(f"Row index {idx} out of range for Excel update.")

    except Exception as e:
        logger.error(f"Failed to update Excel row {row_number}: {e}")
