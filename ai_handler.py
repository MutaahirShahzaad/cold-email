"""
AI Handler Module - Groq Edition 
Uses Groq API (Llama3-70b or Mixtral) to generate AI automation use cases and personalized cold emails.
Enforces strict JSON output parsing and high-converting templates.
Now includes professional PDF Strategy Generation via fpdf2.
"""

import json
import logging
import time
import os
from groq import Groq
from typing import List, Dict, Optional
from fpdf import FPDF

logger = logging.getLogger(__name__)

# Primary high-quality model
PRIMARY_MODEL = "llama-3.3-70b-versatile"
# Instant fallback model if 70B hits rate limits
FALLBACK_MODEL = "llama-3.1-8b-instant"

def get_groq_client(api_key: str) -> Groq:
    """Initialize the Groq client."""
    return Groq(api_key=api_key)

def identify_faults_and_solutions(client: Groq, company_name: str, research_data: str, industry: str = "") -> List[Dict]:
    """
    Identify specific faults, gaps, or inefficiencies in a company and propose AI solutions via Groq.
    Includes automatic truncation and model fallback for better reliability.
    Handles all industry types including Healthcare, Education, Manufacturing, etc.
    """
    # 1. Truncate research to stay within token limits and maintain focus (~6000 chars)
    safe_research = (research_data[:6000] + "...") if len(research_data) > 6000 else research_data
    
    industry_lower = industry.lower() if industry else ""
    
    # Industry-specific guidance
    industry_guidance = ""
    if "hospital" in industry_lower or "healthcare" in industry_lower or "medical" in industry_lower:
        industry_guidance = """
HEALTHCARE INDUSTRY: Look for gaps like:
- Manual patient appointment scheduling causing no-shows
- Paper-based patient records causing retrieval delays
- Manual billing and insurance claim processing errors
- Lack of automated patient follow-up reminders
- Manual inventory tracking for medical supplies"""
    elif "school" in industry_lower or "education" in industry_lower or "university" in industry_lower:
        industry_guidance = """
EDUCATION INDUSTRY: Look for gaps like:
- Manual student enrollment and admission processing
- Paper-based attendance tracking
- Lack of automated parent communication systems
- Manual grading and result compilation
- Inefficient timetable scheduling"""
    elif "textile" in industry_lower or "manufacturing" in industry_lower or "factory" in industry_lower:
        industry_guidance = """
MANUFACTURING INDUSTRY: Look for gaps like:
- Manual quality inspection causing defect rates
- Paper-based inventory tracking causing stockouts
- Manual production scheduling causing delays
- Lack of real-time machine monitoring
- Inefficient supply chain coordination"""
    else:
        industry_guidance = """
GENERAL BUSINESS: Look for operational gaps like:
- Manual data entry causing errors and delays
- Paper-based document management
- Lack of automated reporting and dashboards
- Inefficient customer communication workflows
- Manual lead tracking and follow-up systems"""

    industry_context = f" in the {industry} industry" if industry else ""
    prompt = f"""You are a specialist in business automation and AI solutions. Based on the following research about "{company_name}"{industry_context}:

1. FIRST: Identify the CORE BUSINESS of "{company_name}" (e.g. Healthcare/Hospital, Education/School, Textile/Manufacturing, Retail, Services).
2. SECOND: Identify exactly 3 specific "bottlenecks" or "manual gaps" that are likely slowing them down.
{industry_guidance}

CRITICAL: Match the solution to the industry. For hospitals, focus on patient care. For schools, focus on students. For factories, focus on production.

RESEARCH DATA:
{safe_research}

For each gap, provide a specific AI/Automation solution and a short "service pitch".

CRITICAL: NEVER use "Strategic Audit", "Predictive Layer", "ROI Roadmap", or "Operational Intelligence" in the fault or pitch. Use simple human terms.

You MUST respond with ONLY a valid JSON object. The root object MUST have a single key "faults" whose value is an array of objects.
Each object in the array must have exactly these keys:
- "industry": a 1-2 word description (e.g., "Healthcare", "Textile Manufacturing", "Education")
- "fault": a concise issue (e.g. "Manual patient appointment scheduling") (max 10 words)
- "solution": how AI/Automation fixes it (max 15 words)
- "service_pitch": a 1-sentence human-like pitch.

Example format:
{{
  "faults": [
    {{"industry": "Healthcare", "fault": "Manual patient appointment scheduling causing 15% no-shows", "solution": "AI-powered appointment reminders and automated rescheduling", "service_pitch": "We can help you reduce patient no-shows by 40% with automated reminders."}}
  ]
}}
"""

    response_text = _call_groq(client, prompt, json_mode=True)
    if response_text is None:
        return []
        
    parsed = _parse_json_response(response_text, fallback={})
    raw_faults = parsed.get("faults", [])
    
    # 2. Normalize JSON keys in case the model used non-standard names
    normalized_faults = _normalize_faults(raw_faults, industry or "General")
    
    if not normalized_faults:
        logger.warning(f"Failed to extract meaningful faults for {company_name}. Raw response snapshot: {str(response_text)[:200]}")
        
    return normalized_faults

def _normalize_faults(raw_list: List[Dict], default_industry: str) -> List[Dict]:
    """Map hallucinated keys (manual-gap, description, etc.) to the expected schema."""
    clean = []
    for item in raw_list:
        # Map various names for 'fault'
        fault = item.get("fault") or item.get("manual-gap") or item.get("bottleneck") or item.get("issue") or item.get("gap") or item.get("type")
        # Map various names for 'solution'
        solution = item.get("solution") or item.get("ai_solution") or item.get("fix") or item.get("description")
        # Map various names for 'service_pitch' 
        pitch = item.get("service_pitch") or item.get("pitch") or item.get("impact") or "We can help optimize this workflow."
        # Map industry
        industry = item.get("industry") or default_industry

        if fault and solution:
            clean.append({
                "industry": str(industry).strip(),
                "fault": str(fault).strip()[:80],
                "solution": str(solution).strip()[:100],
                "service_pitch": str(pitch).strip()[:200]
            })
    return clean

# Professional B2B Cold Email Writing Rules - HUMAN & NATURAL
EMAIL_WRITING_RULES = """
🚨🚨🚨 CRITICAL RULES - VIOLATION = EMAIL DELETED 🚨🚨🚨

## RULE 1: 🛑 NEVER SAY "WE HELPED [TARGET COMPANY]"
❌ DEADLY WRONG: "We helped Hanif Jewellers automate inventory"
   → This is FRAUD! You're telling them you helped THEIR company!
✅ RIGHT: "We helped a similar jewelry retailer" or "A similar hospital"

## RULE 2: 🛑 ZERO REPETITION - STRICTLY FORBIDDEN
❌ Line 1: "stores in Lahore, Islamabad, Dubai"
   Line 2: "locations across Lahore, Islamabad, Dubai"
   → SAME INFO TWICE = DELETE LINE 2
✅ Each line must have NEW, DIFFERENT information

## RULE 3: 🛑 BANNED PHRASES - ZERO TOLERANCE
❌ "unique operational challenges" - DELETE
❌ "operational challenges" - DELETE
❌ "streamline operations" - DELETE
❌ "efficiency gains" - DELETE
❌ "As a leading Retail" - WRONG GRAMMAR
✅ "As a leading jewelry retailer" - CORRECT

## RULE 4: 🛑 NO MADE-UP NUMBERS
❌ "25% stockouts reduction, 18% overstocking in 8 weeks"
   → These are LIES if not in research data!
✅ "reduced stockouts significantly" or "cut inventory errors"
✅ OR use numbers ONLY from research data provided

## RULE 5: 🛑 PREMIUM WORDS FOR PREMIUM BRANDS
For jewelry/luxury/hospital/school:
❌ NEVER: "free audit", "no commitment", "quick call"
✅ ALWAYS: "exclusive consultation", "private demo", "personalized assessment"

## RULE 6: 🛑 HUMAN OPENING
❌ "I came across your company while researching..."
✅ "Saw your website yesterday - impressive setup."
✅ "Your site caught my eye - solid operation."

## RULE 7: 🛑 GRAMMAR - COMPLETE BUSINESS TYPE
❌ "As a leading Retail in Lahore"
✅ "As a leading jewelry retailer in Lahore"
❌ "As a leading Healthcare in Pakistan"  
✅ "As a leading healthcare provider in Pakistan"
RULE: business type + retailer/provider/manufacturer/chain

## RULE 8: 🛑 KEEP IT SHORT - 5-6 LINES MAX
Long emails = AI-generated. Short = Human written.

## PERFECT EMAIL EXAMPLE:
"Saw your website - impressive jewelry collection.

I noticed you have multiple store locations but no real-time inventory sync.
That usually means stock discrepancies between stores.

A similar retailer fixed this in 6 weeks. Cut errors by half.

Worth a quick chat?"

Notice: 
- "A similar retailer" NOT "We helped [their company]"
- No repeated locations
- No made-up percentages
- Short and human
"""

def generate_email(client: Groq, company_name: str, contact_name: str, faults_and_solutions: List[Dict], industry: str = "", sender_name: str = "", sender_company: str = "SolHud", sender_phone: str = "", sender_linkedin: str = "https://www.linkedin.com/company/solhud", research_data: str = "") -> Dict:
    """
    Generate a high-converting professional B2B cold email following strict writing rules.
    Maximum 120 words, one CTA, industry-specific language.
    """
    contact_name = contact_name.strip().title()
    sender_name = sender_name.strip().title()

    fault_1 = faults_and_solutions[0].get('fault', 'manual workflow bottlenecks') if faults_and_solutions else 'manual workflow bottlenecks'
    industry_label = faults_and_solutions[0].get('industry', industry) if faults_and_solutions else (industry or "your sector")

    # Truncate research for AI processing
    safe_research = research_data[:5000]

    # Extract company-specific details from research using AI
    extraction_prompt = f"""Analyze this research data about {company_name} and extract key information.

RESEARCH DATA:
{safe_research}

Extract and respond with ONLY a valid JSON object with these keys:
- "products_services": What products or services does this company offer? (1 sentence, max 20 words)
- "business_type": What type of business is this? (e.g., "Textile Manufacturing", "Retail", "Logistics", "Healthcare", "Education")
- "industry_category": Categorize as one of: "Hospital/Healthcare", "School/Education", "Factory/Manufacturing", "Retail", "Services", "Other"
- "location": City/location if mentioned, otherwise "Pakistan"
- "key_fact": One impressive or notable fact about this company (max 15 words) - ONLY if verified in research
- "scale": Company scale if mentioned (e.g., "500+ employees", "nationwide operations")
- "customers_type": Who are their customers? (e.g., "patients", "students", "clients", "businesses") - IMPORTANT for correct terminology

Example:
{{"products_services": "Manufactures cotton yarn and textile fabrics for export", "business_type": "Textile Manufacturing", "industry_category": "Factory/Manufacturing", "location": "Faisalabad", "key_fact": "Exporting to 15+ countries since 1995", "scale": "500+ employees", "customers_type": "businesses"}}"""

    company_details = _call_groq(client, extraction_prompt, json_mode=True)
    parsed_details = _parse_json_response(company_details, fallback={}) if company_details else {}
    
    # Fallback values if extraction fails
    products_services = parsed_details.get("products_services", f"{industry_label} solutions")
    business_type = parsed_details.get("business_type", industry_label)
    industry_category = parsed_details.get("industry_category", "Services")
    location = parsed_details.get("location", "Pakistan")
    key_fact = parsed_details.get("key_fact", "")
    scale = parsed_details.get("scale", "")
    customers_type = parsed_details.get("customers_type", "clients")

    # Generate the complete email following HUMAN rules
    email_prompt = f"""You are writing a personal, casual cold email - NOT a marketing email. Sound like a real person.

{EMAIL_WRITING_RULES}

TARGET: {company_name} ({business_type} in {location})
CONTACT: Mr. {contact_name}
MAIN ISSUE: {fault_1}
CUSTOMERS: {customers_type}

RESEARCH SNIPPETS:
{safe_research[:2000]}

WRITE A HUMAN EMAIL:
1. Opening: Casual, like you just saw their website. "Saw your site..." or "Came across..."
2. Observation: Something SPECIFIC about their business/website you noticed
3. Problem: Mention {fault_1} casually - use ATTRACTIVE alternatives:
   - Instead of "operational challenges" → "time-consuming tasks" or "daily hassles"
   - Instead of "inefficiencies" → "stuff that slows you down" or "repetitive work"
   - Instead of "bottlenecks" → "stuck points" or "wait times"
4. Solution: ONE specific AI fix - "A simple chatbot could..." or "Automated alerts would..."
5. CTA: Low pressure - "Worth a quick chat?" or "Curious to see a demo?"

Keep it UNDER 80 words. Sound like a friend, not a company.

Respond with ONLY valid JSON:
{{"subject": "Short subject (under 8 words)", "body": "Dear Mr. {contact_name},\\n\\n[Your casual email body - 5-6 lines max]\\n\\nBest Regards,\\nSolhod Team,\\n[in] Solhod"}}"""

    response_text = _call_groq(client, email_prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})
    
    if not result or "subject" not in result or "body" not in result:
        # Fallback email - HUMAN TONE
        subject = f"{company_name} - quick question"
        body = (
            f"Dear Mr. {contact_name},\n\n"
            f"Saw your website - solid {business_type} operation.\n\n"
            f"One thing: {fault_1.lower()}. Pretty common issue.\n\n"
            f"A simple automation could fix this. Took another client 3 weeks.\n\n"
            f"Worth a quick chat?\n\n"
            f"Best Regards,\n"
            f"Solhod Team,\n"
            f"[in] Solhod"
        )
        result = {"subject": subject, "body": body}
    
    # Remove any existing signature and ensure correct one
    body = result["body"]
    # Remove any existing "Best" or "Regards" signatures
    if "Best" in body or "Regards" in body or "Sincerely" in body:
        # Find and remove signature block
        for sig_start in ["\n\nBest", "\n\nRegards", "\n\nSincerely", "\nBest", "\nRegards", "\nSincerely"]:
            if sig_start in body:
                body = body[:body.find(sig_start)]
                break
    
    # Post-processing: Remove banned phrases and fix common issues
    body = _clean_email_body(body)
    
    # Ensure body ends properly and add correct signature with LinkedIn logo
    body = body.rstrip()
    # LinkedIn logo image with Solhod text
    linkedin_signature = """Best Regards,
Solhod Team,
<img src="https://upload.wikimedia.org/wikipedia/commons/c/ca/LinkedIn_logo_initials.png" width="16" height="16" style="vertical-align: middle;"> Solhod"""
    result["body"] = body + "\n\n" + linkedin_signature

    return result

def _clean_email_body(body: str) -> str:
    """Remove banned phrases, error messages, and fix common AI mistakes."""
    
    # === CRITICAL: Fix "We helped [target company]" FRAUD ===
    # This must be fixed BEFORE any other processing
    # Pattern: "We helped [Company Name]" -> "We helped a similar [industry] business"
    import re
    
    # Find and fix "We helped [Company Name]" patterns
    fraud_patterns = [
        r"We helped ([A-Z][a-zA-Z\s]+) (automate|improve|streamline|reduce|increase)",
        r"We've helped ([A-Z][a-zA-Z\s]+) (automate|improve|streamline|reduce|increase)",
    ]
    
    for pattern in fraud_patterns:
        matches = re.findall(pattern, body)
        for match in matches:
            company_in_match = match[0].strip()
            # Replace with "a similar [industry] business"
            old_phrase = f"We helped {company_in_match}"
            body = body.replace(old_phrase, "We helped a similar business")
            old_phrase2 = f"We've helped {company_in_match}"
            body = body.replace(old_phrase2, "We've helped a similar business")
    
    # === CRITICAL: Remove error messages that leaked into emails ===
    error_patterns = [
        "Unknown, unable to retrieve information",
        "unable to retrieve",
        "not available",
        "No notable facts",
        "no notable facts",
        "N/A",
        "null",
        "None",
        "Error:",
        "error:",
        "Not available",
        "DO NOT MAKE UP",
    ]
    
    for pattern in error_patterns:
        if pattern in body:
            # Remove the entire sentence containing error
            sentences = body.split('. ')
            cleaned = []
            for s in sentences:
                if pattern not in s:
                    cleaned.append(s)
            body = '. '.join(cleaned)
    
    # === Remove slash in industry names (unprofessional) ===
    slash_fixes = [
        ("Healthcare/Hospital", "healthcare facility"),
        ("Healthcare / Hospital", "healthcare facility"),
        ("Retail/Manufacturing", "retail business"),
        ("Education/School", "educational institution"),
        ("Automotive/Manufacturing", "automotive manufacturer"),
        ("Textile/Manufacturing", "textile manufacturer"),
    ]
    for wrong, right in slash_fixes:
        body = body.replace(wrong, right)
    
    # === BANNED PHRASES - Remove entire sentence ===
    banned_phrases = [
        "unique operational challenges",
        "operational challenges",
        "streamline your operations",
        "streamline operations",
        "creating inefficiencies",
        "creates errors and delays",
        "leveraging AI",
        "I'm reaching out to",
        "I am reaching out to",
        "free audit",
        "process audit",
        "efficiency check",
        "complimentary audit",
        "no commitment",
        "operational inefficiencies",
        "workflow bottlenecks",
        "manual bottlenecks",
        "improve efficiency",
        "efficiency gains",
        "optimize your",
        "cutting-edge",
        "innovative solutions",
        "leading provider",
        "industry leader",
    ]
    
    for phrase in banned_phrases:
        if phrase.lower() in body.lower():
            sentences = body.split('. ')
            cleaned_sentences = []
            for sentence in sentences:
                if phrase.lower() not in sentence.lower():
                    cleaned_sentences.append(sentence)
            body = '. '.join(cleaned_sentences)
    
    # === GRAMMAR FIXES ===
    grammar_fixes = {
        "As a leading Healthcare": "As a leading healthcare provider",
        "As a leading healthcare": "As a leading healthcare provider",
        "As a leading Hospital": "As a leading hospital",
        "As a leading Retail": "As a leading retail chain",
        "As a leading retail": "As a leading retail chain",
        "As a leading Automotive Manufacturing": "As a leading automotive manufacturer",
        "As a leading automotive manufacturing": "As a leading automotive manufacturer",
        "As a leading Textile": "As a leading textile manufacturer",
        "As a leading textile": "As a leading textile manufacturer",
        "As a leading Education": "As a leading educational institution",
        "As a leading education": "As a leading educational institution",
        "As a leading Manufacturing": "As a leading manufacturer",
        "As a leading School": "As a leading school",
        "As a leading University": "As a leading university",
    }
    
    for wrong, right in grammar_fixes.items():
        if wrong in body:
            body = body.replace(wrong, right)
    
    # === Replace "free audit" with premium offer ===
    body = body.replace("free audit", "exclusive consultation")
    body = body.replace("Free audit", "Exclusive consultation")
    body = body.replace("complimentary audit", "exclusive consultation")
    
    # === Remove duplicate sentences ===
    sentences = body.split('. ')
    seen = set()
    unique_sentences = []
    for s in sentences:
        s_clean = s.strip().lower()
        if s_clean not in seen and len(s_clean) > 10:
            seen.add(s_clean)
            unique_sentences.append(s.strip())
    body = '. '.join(unique_sentences)
    
    return body

def generate_strategy_report(client: Groq, company_name: str, research_data: str) -> str:
    """
    Generate a detailed AI Implementation Roadmap (2-page strategy text) via Groq.
    """
    safe_research = research_data[:10000]
    prompt = f"""You are a Lead AI Consultant at SolHud. Write a DETAILED "AI Strategy Proposal" for {company_name}.
    
STRUCTURE:
1. EXECUTIVE SUMMARY: A high-level overview of {company_name}'s current operations and the untapped ROI of AI.
2. CURRENT GAPS & INEFFICIENCIES: Identify 3-4 specific manual bottlenecks found in research.
3. SOLHUD SOLUTIONS: Describe how our proprietary AI workflows (Alerts, Dashboards, Automated Reminders) solve these.
4. ROADMAP: A 30-60-90 day implementation plan.
5. ESTIMATED SAVINGS: Calculated hours/money saved per month.

TONE: Professional, world-class, data-driven.
RESEARCH DATA:
{safe_research}

Respond with only the final report text, properly formatted with clear section headers.
"""
    report_text = _call_groq(client, prompt)
    return report_text or "No strategy could be generated at this time."

def create_pdf_report(filename: str, report_content: str, company_name: str):
    """
    Convert the generated report text into a professional PDF using fpdf2.
    """
    class StrategyPDF(FPDF):
        def header(self):
            if self.page_no() == 1:
                self.set_font('helvetica', 'B', 20)
                self.set_text_color(0, 51, 102) # Dark Blue
                self.cell(0, 10, 'SOLHUD AI STRATEGY PROPOSAL', 0, 1, 'C')
                self.set_font('helvetica', 'I', 12)
                self.cell(0, 10, f'Custom Efficiency Roadmap for {company_name}', 0, 1, 'C')
                self.ln(10)

        def footer(self):
            self.set_y(-15)
            self.set_font('helvetica', 'I', 8)
            self.cell(0, 10, f'Page {self.page_no()} | Confidential AI Roadmap prepared for {company_name} | solhud.com', 0, 0, 'C')

    pdf = StrategyPDF()
    pdf.add_page()
    pdf.set_font('helvetica', '', 11)
    pdf.set_text_color(33, 33, 33)

    # Replace potential non-latin characters that might break PDF
    fixed_content = report_content.encode('latin-1', 'replace').decode('latin-1')
    
    sections = fixed_content.split('\n\n')
    for section in sections:
        # Check if it looks like a header (all caps or starts with numbers/dashes)
        if section.isupper() or section.startswith('SECTION') or section.startswith('1.') or section.startswith('2.'):
            pdf.set_font('helvetica', 'B', 13)
            pdf.set_text_color(0, 51, 102)
            pdf.multi_cell(0, 8, section.strip())
            pdf.ln(2)
            pdf.set_font('helvetica', '', 11)
            pdf.set_text_color(33, 33, 33)
        else:
            pdf.multi_cell(0, 6, section.strip())
            pdf.ln(4)

    os.makedirs(os.path.dirname(filename), exist_ok=True)
    pdf.output(filename)
    logger.info(f"PDF Strategy generated successfully: {filename}")

def generate_followup_email(client: Groq, company_name: str, contact_name: str, sender_name: str = "", sender_company: str = "SolHud", sender_phone: str = "", sender_linkedin: str = "https://www.linkedin.com/company/solhud", followup_count: int = 1) -> Dict:
    """
    Generate a personalized follow-up nudge email with Nexlab branding via Groq.
    """
    prompt = f"""You are a professional B2B outreach specialist. Write a very brief, friendly follow-up email to {contact_name} at {company_name}.
This is follow-up number {followup_count}.

OUTLINE:
1. GREETING: "Dear Mr. {contact_name},"
2. NUDGE: Briefly remind them about the free 15-minute audit of their AI automation we discussed for {company_name}.
3. ASK: "Are you open to a quick chat next week, or should I reach out later?"

You MUST respond with ONLY a valid JSON object:
{{"subject": "Re: {company_name} - 40% Efficiency Gain in 30 Days", "body": "Dear Mr. {contact_name},\\n\\nI'm just following up..."}}
"""
    response_text = _call_groq(client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result or "subject" not in result or "body" not in result:
        result = {
            "subject": f"Re: {company_name} - Outreach",
            "body": f"Dear Mr. {contact_name},\n\nI'm just following up on my previous email. Would you be open to a quick 15-minute audit session for {company_name} this week?"
        }

    # Ensure signature with LinkedIn logo is appended
    if "Best regards" not in result["body"] and sender_name not in result["body"]:
        linkedin_signature = """Best Regards,
Solhod Team,
<img src="https://upload.wikimedia.org/wikipedia/commons/c/ca/LinkedIn_logo_initials.png" width="16" height="16" style="vertical-align: middle;"> Solhod"""
        result["body"] += "\n\n" + linkedin_signature

    return result

def is_interested(client: Groq, email_body: str) -> bool:
    """
    Use Groq to determine if a lead's reply indicates interest.
    Specifically handles "Yes", "Sure", "Bilkul", "Zaroor", and interested questions.
    """
    prompt = f"""Analyze the lead's email reply. Determine if they are expressing interest in a 15-minute audit, presentation, or more info.
Also detect Urdu expressions like "Bilkul", "Zaroor", "Haan", or "Submit kar dein".

REPLY BODY:
{email_body[:2000]}

Respond with ONLY a JSON object:
{{"interested": true}} if they want the info.
{{"interested": false}} if they are saying no, asking to be removed, or just a negative reaction.
"""
    response_text = _call_groq(client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={"interested": False})
    return result.get("interested", False)

def generate_asset_email(client: Groq, company_name: str, contact_name: str, sender_name: str = "", sender_company: str = "SolHud", sender_phone: str = "", sender_linkedin: str = "https://www.linkedin.com/company/solhud") -> Dict:
    """
    Generate the 2nd email delivering the AI asset with SolHud branding via Groq.
    """
    prompt = f"""You are a Lead AI Strategist at SolHud. Write a very brief, friendly follow-up email to {contact_name} at {company_name} delivering their custom "AI strategy PDF".
    
OUTLINE:
1. GREETING: "Dear Mr. {contact_name},"
2. ACKNOWLEDGEMENT: "Great to hear from you."
3. DELIVERY: "As promised, I've attached your tailored 2-page Audit Report for {company_name}. It outlines exactly how automated workflows can solve the manual bottlenecks we identified."
4. CTA: "Do you have 10-15 minutes later this week for our brief audit walkthrough?"

You MUST respond with ONLY a valid JSON object:
{{"subject": "As promised: Custom Audit Report for {company_name}", "body": "Dear Mr. {contact_name},\\n\\nGreat to hear from you! I have attached..."}}
"""
    response_text = _call_groq(client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})
    
    if not result or "body" not in result:
        result = {
            "subject": f"As promised: Audit Report for {company_name}",
            "body": f"Dear Mr. {contact_name},\n\nGreat to hear from you! As promised, I have attached the initial audit improvements for {company_name}.\n\nDo you have 10-15 minutes later this week for a quick walkthrough?"
        }
    
    # Ensure signature with LinkedIn logo is appended
    if "Best regards" not in result["body"] and sender_name not in result["body"]:
        linkedin_signature = """Best Regards,
Solhod Team,
<img src="https://upload.wikimedia.org/wikipedia/commons/c/ca/LinkedIn_logo_initials.png" width="16" height="16" style="vertical-align: middle;"> Solhod"""
        result["body"] += "\n\n" + linkedin_signature

    return result

def _call_groq(client: Groq, prompt: str, retries: int = 2, json_mode: bool = False) -> Optional[str]:
    """
    Call Groq API with robust fallback. 
    Tries 70B variant first, falls back to 8B on 429 errors.
    """
    models_to_try = [PRIMARY_MODEL, FALLBACK_MODEL]
    
    for model in models_to_try:
        completion_kwargs = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 2048,
        }
        
        if json_mode:
            completion_kwargs["response_format"] = {"type": "json_object"}
            if "JSON" not in prompt:
                completion_kwargs["messages"][0]["content"] += "\nRespond with ONLY valid JSON."
                
        for attempt in range(retries):
            try:
                response = client.chat.completions.create(**completion_kwargs)
                return response.choices[0].message.content.strip()
            except Exception as e:
                err_msg = str(e).lower()
                
                # If hit rate limit, break retry loop and try NEXT model immediately
                if "rate limit" in err_msg or "429" in err_msg or "tokens" in err_msg:
                    logger.warning(f"Rate limit hit on {model}. Attempting fallback...")
                    break 
                
                wait_time = (attempt + 1) * 2
                logger.warning(f"Groq {model} attempt {attempt+1} failed: {e}. Retrying in {wait_time}s...")
                if attempt < retries - 1:
                    time.sleep(wait_time)
                else:
                    logger.error(f"All retries failed for model {model}.")
    
    return None

def _parse_json_response(response: str, fallback):
    """Parse JSON response string with cleaning logic."""
    if not response:
        return fallback

    cleaned = response.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]
        if cleaned.endswith("```"):
            cleaned = cleaned.rsplit("\n", 1)[0]
        cleaned = cleaned.strip()
    
    if cleaned.lower().startswith("json"):
        cleaned = cleaned[4:].strip()

    try:
        data = json.loads(cleaned)
        # Handle cases where model wraps response in a 'json' key
        if len(data.keys()) == 1 and ("json" in data or "response" in data):
            inner = list(data.values())[0]
            if isinstance(inner, dict): return inner
        return data
    except json.JSONDecodeError:
        try:
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start != -1 and end != -1:
                return json.loads(cleaned[start:end+1])
        except Exception:
            pass
        return fallback