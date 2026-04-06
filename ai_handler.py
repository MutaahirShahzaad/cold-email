"""
AI Handler Module - Professional Cold Email Edition
Uses Groq API (Llama3-70b) to generate AI automation use cases and personalized cold emails.
Enforces strict JSON output, human-like tone, and verified data only.

KEY FIXES APPLIED:
1. Zero repetition of company info in emails
2. No banned generic phrases ("unique operational challenges" etc.)
3. No fake/unverified numbers
4. Correct grammar for all industry types
5. Premium language for luxury/hospital brands
6. Case study NEVER uses prospect's own company name
7. No error messages leaking into emails
8. Research verification before making claims
9. Human-sounding opening lines
10. Single CTA only
"""

import json
import logging
import time
import os
import re
from groq import Groq
from typing import List, Dict, Optional
from fpdf import FPDF

logger = logging.getLogger(__name__)

PRIMARY_MODEL = "llama-3.3-70b-versatile"
FALLBACK_MODEL = "llama-3.1-8b-instant"

PREMIUM_KEYWORDS = [
    "jewelry", "jewellery", "luxury", "watches", "hotel",
    "hospital", "healthcare", "medical", "clinic",
    "law firm", "legal", "finance", "investment", "bank"
]


def get_groq_client(api_key: str) -> Groq:
    return Groq(api_key=api_key)


def _is_premium_brand(industry: str) -> bool:
    return any(word in industry.lower() for word in PREMIUM_KEYWORDS)


EMAIL_WRITING_RULES = """
══════════════════════════════════════════
PROFESSIONAL COLD EMAIL — 10 STRICT RULES
══════════════════════════════════════════

RULE 1 ⛔ NEVER USE THE PROSPECT'S COMPANY NAME IN CASE STUDY
❌ "We helped Hanif Jewellers automate inventory" → FRAUD
✅ "We helped a similar jewelry retailer"

RULE 2 ⛔ ZERO REPETITION — ONE FACT, ONE TIME ONLY
❌ Line 1: "stores in Lahore, Islamabad, Dubai"
   Line 2: "locations across Lahore, Islamabad, Dubai"
✅ Each sentence = NEW information only

RULE 3 ⛔ BANNED PHRASES — NEVER USE
❌ "unique operational challenges"
❌ "operational challenges"
❌ "streamline operations"
❌ "efficiency gains"
❌ "As a leading Retail" (wrong grammar)
❌ "As a leading Healthcare" (wrong grammar)
❌ "leveraging AI" / "cutting-edge" / "innovative solutions"
❌ "I'm reaching out to [Company Name]"
❌ "no commitment required"

RULE 4 ⛔ NO INVENTED NUMBERS
❌ "25% reduction in 8 weeks" — unless from verified research
✅ "cut stockouts significantly" or "reduced errors noticeably"

RULE 5 ⛔ PREMIUM BRANDS = PREMIUM LANGUAGE
For jewelry/luxury/hospitals/banks:
❌ "free audit" / "quick call" / "no commitment"
✅ "exclusive consultation" / "private walkthrough" / "confidential session"

RULE 6 ⛔ CORRECT GRAMMAR — FULL BUSINESS TYPE
❌ "As a leading Retail in Lahore"
✅ "As a leading retail chain in Lahore"
❌ "As a leading Healthcare in Pakistan"
✅ "As a leading healthcare provider in Pakistan"
Formula: "As a leading [full business description] in [location]"

RULE 7 ⛔ CORRECT AUDIENCE WORDS
Hospitals → "patients" (NEVER "businesses" or "clients")
Schools → "students"
Retail → "customers"
B2B → "clients"

RULE 8 ⛔ MAXIMUM 6 LINES TOTAL
Long email = AI-generated. Short = Human-written.

RULE 9 ⛔ HUMAN OPENING — NOT CORPORATE
❌ "I've been deeply impressed by your extensive product portfolio"
✅ "Came across your website — solid operation."
✅ "Your name keeps coming up in Lahore's jewelry circles."

RULE 10 ⛔ ONE CTA ONLY
❌ "Reply, visit our site, or book a call"
✅ "Worth a quick chat this week?"
"""


def identify_faults_and_solutions(client: Groq, company_name: str, research_data: str, industry: str = "") -> List[Dict]:
    safe_research = (research_data[:6000] + "...") if len(research_data) > 6000 else research_data
    industry_lower = industry.lower() if industry else ""

    if any(w in industry_lower for w in ["hospital", "healthcare", "medical", "clinic"]):
        guidance = "Focus on: appointment scheduling, patient record management, billing errors, staff admin burden"
    elif any(w in industry_lower for w in ["school", "education", "university"]):
        guidance = "Focus on: enrollment processes, attendance tracking, parent communication, grading"
    elif any(w in industry_lower for w in ["textile", "manufacturing", "factory"]):
        guidance = "Focus on: inventory tracking, production records, supplier coordination, quality inspection"
    elif any(w in industry_lower for w in ["jewelry", "jewellery", "luxury"]):
        guidance = "Focus on: multi-store inventory sync, stock discrepancies, customer purchase history, reorder delays"
    elif any(w in industry_lower for w in ["retail", "store"]):
        guidance = "Focus on: inventory stockouts, multi-location stock sync, manual reporting, reorder triggers"
    else:
        guidance = "Focus on: manual data entry, document management, automated reporting, customer follow-up"

    prompt = f"""You are a business automation specialist. Analyze research about "{company_name}" ({industry}).

{guidance}

IMPORTANT: Only identify problems that are REASONABLE to assume for this industry.
NEVER invent specific delays ("30-minute delay") or metrics unless in research.

RESEARCH:
{safe_research}

Respond ONLY with valid JSON:
{{"faults": [{{"industry": "Healthcare", "fault": "Manual appointment reminders causing no-shows", "solution": "Automated SMS/WhatsApp reminders", "service_pitch": "We can automate reminders so staff focus on care."}}]}}"""

    response_text = _call_groq(client, prompt, json_mode=True)
    if not response_text:
        return []
    parsed = _parse_json_response(response_text, fallback={})
    return _normalize_faults(parsed.get("faults", []), industry or "General")


def _normalize_faults(raw_list: List[Dict], default_industry: str) -> List[Dict]:
    clean = []
    for item in raw_list:
        fault = item.get("fault") or item.get("bottleneck") or item.get("issue") or item.get("gap")
        solution = item.get("solution") or item.get("fix") or item.get("ai_solution")
        pitch = item.get("service_pitch") or item.get("pitch") or ""
        industry = item.get("industry") or default_industry
        if fault and solution:
            clean.append({
                "industry": str(industry).strip(),
                "fault": str(fault).strip()[:100],
                "solution": str(solution).strip()[:150],
                "service_pitch": str(pitch).strip()[:250]
            })
    return clean


def generate_email(client: Groq, company_name: str, contact_name: str, faults_and_solutions: List[Dict],
                   industry: str = "", sender_name: str = "", sender_company: str = "Solhod",
                   sender_phone: str = "", sender_linkedin: str = "https://www.linkedin.com/company/solhod",
                   research_data: str = "") -> Dict:

    contact_name = contact_name.strip().title()
    fault_1 = faults_and_solutions[0].get("fault", "manual workflow issues") if faults_and_solutions else "manual workflow issues"
    industry_label = faults_and_solutions[0].get("industry", industry) if faults_and_solutions else (industry or "business")
    is_premium = _is_premium_brand(industry_label)
    safe_research = research_data[:5000]

    # Extract verified company facts
    extraction_prompt = f"""Extract ONLY verified facts from this research about {company_name}.
DO NOT invent or assume anything not in the research.

RESEARCH:
{safe_research}

Respond ONLY with valid JSON:
{{"business_type": "full description e.g. luxury jewelry retailer",
  "location": "primary city",
  "key_fact": "one verified impressive fact or empty string",
  "scale": "e.g. 9 stores / 670 beds / 14000 employees or empty string",
  "customers_type": "patients/students/customers/clients",
  "notable_achievement": "certification or award or empty string"}}"""

    raw_details = _call_groq(client, extraction_prompt, json_mode=True)
    details = _parse_json_response(raw_details, fallback={}) if raw_details else {}

    business_type = details.get("business_type", industry_label) or industry_label
    location = details.get("location", "Pakistan") or "Pakistan"
    key_fact = details.get("key_fact", "") or ""
    scale = details.get("scale", "") or ""
    customers_type = details.get("customers_type", "clients") or "clients"
    notable_achievement = details.get("notable_achievement", "") or ""

    # Clean error strings from extracted fields
    for err_word in ["unknown", "unable", "n/a", "not available", "null", "none", "not mentioned"]:
        if err_word in key_fact.lower(): key_fact = ""
        if err_word in scale.lower(): scale = ""
        if err_word in notable_achievement.lower(): notable_achievement = ""

    cta = ("Would you be open to a private 15-minute consultation?" if is_premium
           else "Worth a quick 15-minute call this week?")

    verified_facts = []
    if key_fact and len(key_fact) > 5: verified_facts.append(key_fact)
    if scale and len(scale) > 2: verified_facts.append(f"Scale: {scale}")
    if notable_achievement and len(notable_achievement) > 5: verified_facts.append(notable_achievement)
    facts_str = "\n".join(verified_facts) if verified_facts else "Use general industry knowledge only."

    email_prompt = f"""Write a personal B2B cold email. Sound exactly like a human professional.

{EMAIL_WRITING_RULES}

DETAILS:
- Company: {company_name}
- Contact: Mr. {contact_name}
- Business: {business_type} in {location}
- Customers: {customers_type}
- Main Problem: {fault_1}
- Premium Brand: {is_premium}
- CTA: {cta}

VERIFIED FACTS (use only these, don't invent more):
{facts_str}

WRITE NOW:
- "Dear Mr. {contact_name},"
- Line 1: Casual observation about {company_name} (use a verified fact if available)
- Line 2: Their specific situation re: {fault_1} (NEW info, don't repeat line 1)
- Line 3: Business consequence — brief, honest, NO fake numbers
- Line 4: "A similar {business_type} fixed this..." (NEVER say {company_name} here)
- Line 5: {cta}
- Under 100 words total

JSON only: {{"subject": "short subject max 8 words", "body": "Dear Mr. {contact_name},\\n\\n[body]"}}"""

    response_text = _call_groq(client, email_prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result or "subject" not in result or "body" not in result:
        result = {
            "subject": f"Quick question — {company_name}",
            "body": (
                f"Dear Mr. {contact_name},\n\n"
                f"Came across {company_name} — impressive {business_type} in {location}.\n\n"
                f"One thing that usually affects businesses at this scale: {fault_1.lower()}.\n\n"
                f"A similar {business_type} addressed this recently. Results were noticeable.\n\n"
                f"{cta}"
            )
        }

    body = _clean_email_body(result["body"], company_name, business_type)

    # Remove any AI-generated signature
    for sig in ["\n\nBest", "\n\nRegards", "\n\nSincerely", "\nBest", "\nRegards"]:
        if sig in body:
            body = body[:body.find(sig)]
            break

    body = body.rstrip()
    # LinkedIn logo image with Solhod text (not link)
    linkedin_signature = """Best Regards,
Solhud Team,
<img src="https://upload.wikimedia.org/wikipedia/commons/c/ca/LinkedIn_logo_initials.png" width="16" height="16" style="vertical-align: middle;"> Solhod"""
    body += "\n\n" + linkedin_signature

    result["body"] = body
    result["subject"] = _clean_subject(result.get("subject", f"Quick question — {company_name}"), company_name)
    return result


def _clean_subject(subject: str, company_name: str = "") -> str:
    bad_words = ["revolutionize", "transform", "leverage", "unlock potential", "boost your", "maximize", "skyrocket"]
    for bad in bad_words:
        if bad.lower() in subject.lower():
            return f"Quick question — {company_name}" if company_name else "Quick question"
    return subject[:60]


def _clean_email_body(body: str, company_name: str = "", business_type: str = "") -> str:
    industry_hint = business_type.split()[0].lower() if business_type else "business"

    # Fix 1: Fraud fix — "We helped [Target Company]"
    if company_name:
        fraud_patterns = [
            rf"We(?:'ve| have) helped {re.escape(company_name)}\b",
            rf"We(?:'ve| have) worked with {re.escape(company_name)}\b",
            rf"We(?:'ve| have) assisted {re.escape(company_name)}\b",
        ]
        for pat in fraud_patterns:
            body = re.sub(pat, f"We helped a similar {industry_hint}", body, flags=re.IGNORECASE)

    # Generic "We helped [Any Company]" pattern
    body = re.sub(
        r"We(?:'ve| have) helped ([A-Z][a-zA-Z\s&'-]{2,30})\s+(automate|improve|streamline|reduce|increase|fix|solve)",
        f"We helped a similar {industry_hint}",
        body, flags=re.IGNORECASE
    )

    # Fix 2: Error/system messages
    error_strings = [
        "Unknown, unable to retrieve information", "unable to retrieve",
        "Not available", "not available", "No notable facts", "no notable facts",
        "N/A", "null", "None found", "Error:", "error:", "DO NOT MAKE UP",
        "I cannot", "I'm unable", "[Company Name]", "[Industry]", "[Location]",
        "RESEARCH DATA:", "SOURCE 1:", "SOURCE 2:", "SOURCE 3:"
    ]
    for err in error_strings:
        if err in body:
            sentences = body.split(". ")
            body = ". ".join(s for s in sentences if err not in s)

    # Fix 3: Slash industry names
    slash_fixes = [
        ("Healthcare/Hospital", "healthcare provider"), ("Hospital/Healthcare", "healthcare provider"),
        ("Retail/Manufacturing", "retail business"), ("Education/School", "educational institution"),
        ("School/Education", "educational institution"), ("Automotive/Manufacturing", "automotive manufacturer"),
        ("Textile/Manufacturing", "textile manufacturer"), ("IT/Software", "technology company"),
    ]
    for wrong, right in slash_fixes:
        body = body.replace(wrong, right)

    # Fix 4: Grammar — "As a leading X"
    grammar_patterns = [
        (r"As a leading Retail\b(?! chain| brand| store)", "As a leading retail chain"),
        (r"As a leading Healthcare\b(?! provider| facility)", "As a leading healthcare provider"),
        (r"As a leading Hospital\b", "As a leading hospital"),
        (r"As a leading Medical\b", "As a leading medical center"),
        (r"As a leading Automotive Manufacturing\b", "As a leading automotive manufacturer"),
        (r"As a leading Manufacturing\b(?! company)", "As a leading manufacturer"),
        (r"As a leading Textile\b(?! manufacturer)", "As a leading textile manufacturer"),
        (r"As a leading Education\b(?! institution)", "As a leading educational institution"),
        (r"As a leading Jewelry\b(?! retailer)", "As a leading jewelry retailer"),
        (r"As a leading Jewellery\b(?! retailer)", "As a leading jewellery retailer"),
        (r"As a leading Logistics\b(?! company)", "As a leading logistics company"),
    ]
    for pattern, replacement in grammar_patterns:
        body = re.sub(pattern, replacement, body, flags=re.IGNORECASE)

    # Fix 5: Banned phrases
    banned = [
        "unique operational challenges", "operational challenges",
        "streamline your operations", "streamline operations",
        "creating inefficiencies", "creates inefficiencies",
        "creates errors and delays", "leveraging AI",
        "cutting-edge", "innovative solutions", "industry leader",
        "leading provider", "I'm reaching out to", "I am reaching out to",
        "free audit", "process audit", "complimentary audit",
        "efficiency check", "no commitment required",
        "operational inefficiencies", "manual bottlenecks",
        "workflow bottlenecks", "improve efficiency", "efficiency gains",
        "optimize your", "pain points", "value proposition",
        "digital transformation", "game changer",
        "I noticed that As a leading", "noticed that As a",
        "and noticed that", "you face unique",
    ]
    for phrase in banned:
        if phrase.lower() in body.lower():
            parts = body.split(". ")
            body = ". ".join(p for p in parts if phrase.lower() not in p.lower())

    # Fix 6: Replace "free audit" everywhere
    body = re.sub(r"\bfree audit\b", "exclusive consultation", body, flags=re.IGNORECASE)
    body = re.sub(r"\bcomplimentary audit\b", "exclusive consultation", body, flags=re.IGNORECASE)

    # Fix 7: Remove duplicate sentences
    paragraphs = body.split("\n\n")
    clean_paragraphs = []
    seen = set()
    for para in paragraphs:
        sentences = para.split(". ")
        unique = []
        for s in sentences:
            norm = re.sub(r'\s+', ' ', s.strip().lower())
            if norm and norm not in seen and len(norm) > 8:
                seen.add(norm)
                unique.append(s.strip())
        if unique:
            clean_paragraphs.append(". ".join(unique))
    body = "\n\n".join(clean_paragraphs)

    # Fix 8: "I'm reaching out to [Company]"
    body = re.sub(
        r"I(?:'m| am) reaching out to [A-Z][a-zA-Z\s&'-]+[,.]",
        "I came across your company and",
        body
    )

    # Fix 9: Clean whitespace
    body = re.sub(r' {2,}', ' ', body)
    body = re.sub(r'\n{3,}', '\n\n', body)

    return body.strip()


def generate_strategy_report(client: Groq, company_name: str, research_data: str) -> str:
    safe_research = research_data[:10000]
    prompt = f"""You are a Lead AI Consultant at Solhud. Write a detailed AI Strategy Proposal for {company_name}.

Sections:
1. EXECUTIVE SUMMARY
2. CURRENT GAPS & INEFFICIENCIES (3-4 specific gaps from research)
3. SOLHUD SOLUTIONS (how our AI workflows solve each gap)
4. ROADMAP (30-60-90 day plan)
5. ESTIMATED SAVINGS (conservative monthly estimates)

Tone: Professional, data-driven.
Research: {safe_research}

Write the full report with clear section headers."""
    return _call_groq(client, prompt) or "No strategy could be generated."


def create_pdf_report(filename: str, report_content: str, company_name: str):
    class StrategyPDF(FPDF):
        def header(self):
            if self.page_no() == 1:
                self.set_font("helvetica", "B", 20)
                self.set_text_color(0, 51, 102)
                self.cell(0, 10, "SOLHUD AI STRATEGY PROPOSAL", 0, 1, "C")
                self.set_font("helvetica", "I", 12)
                self.cell(0, 10, f"Custom Efficiency Roadmap for {company_name}", 0, 1, "C")
                self.ln(10)

        def footer(self):
            self.set_y(-15)
            self.set_font("helvetica", "I", 8)
            self.cell(0, 10, f"Page {self.page_no()} | Confidential | solhud.com", 0, 0, "C")

    pdf = StrategyPDF()
    pdf.add_page()
    pdf.set_font("helvetica", "", 11)
    pdf.set_text_color(33, 33, 33)
    fixed = report_content.encode("latin-1", "replace").decode("latin-1")
    for section in fixed.split("\n\n"):
        stripped = section.strip()
        if not stripped:
            continue
        if stripped.isupper() or re.match(r"^\d+\.", stripped):
            pdf.set_font("helvetica", "B", 13)
            pdf.set_text_color(0, 51, 102)
            pdf.multi_cell(0, 8, stripped)
            pdf.ln(2)
            pdf.set_font("helvetica", "", 11)
            pdf.set_text_color(33, 33, 33)
        else:
            pdf.multi_cell(0, 6, stripped)
            pdf.ln(4)
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    pdf.output(filename)
    logger.info(f"PDF generated: {filename}")


def generate_followup_email(client: Groq, company_name: str, contact_name: str,
                            sender_name: str = "", sender_company: str = "Solhud",
                            sender_phone: str = "", sender_linkedin: str = "https://www.linkedin.com/company/solhud",
                            followup_count: int = 1) -> Dict:
    prompt = f"""Write a very short friendly follow-up email to {contact_name} at {company_name}. Follow-up #{followup_count}.
Rules: Under 50 words. One soft CTA. No banned phrases. No "free audit".
JSON only: {{"subject": "Re: {company_name}", "body": "Dear Mr. {contact_name},\\n\\n..."}}"""

    response_text = _call_groq(client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result or "body" not in result:
        result = {
            "subject": f"Re: {company_name} — following up",
            "body": f"Dear Mr. {contact_name},\n\nJust circling back on my previous note.\n\nStill worth a 15-minute call if timing works?\n\n"
        }

    body = _clean_email_body(result["body"], company_name)
    for sig in ["\n\nBest", "\n\nRegards", "\nBest", "\nRegards"]:
        if sig in body:
            body = body[:body.find(sig)]
            break
    body = body.rstrip()
    # LinkedIn logo image with Solhod text (not link)
    linkedin_signature = """Best Regards,
Solhud Team,
<img src="https://upload.wikimedia.org/wikipedia/commons/c/ca/LinkedIn_logo_initials.png" width="16" height="16" style="vertical-align: middle;"> Solhod"""
    body += "\n\n" + linkedin_signature
    result["body"] = body
    return result


def generate_asset_email(client: Groq, company_name: str, contact_name: str,
                         sender_name: str = "", sender_company: str = "Solhud",
                         sender_phone: str = "", sender_linkedin: str = "https://www.linkedin.com/company/solhud") -> Dict:
    prompt = f"""Write a brief friendly email to {contact_name} at {company_name} delivering their strategy report.
Under 60 words. Professional but warm. One CTA.
JSON only: {{"subject": "As promised: Strategy Report for {company_name}", "body": "Dear Mr. {contact_name},\\n\\n..."}}"""

    response_text = _call_groq(client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result or "body" not in result:
        result = {
            "subject": f"As promised: Strategy Report for {company_name}",
            "body": f"Dear Mr. {contact_name},\n\nGreat to hear from you. Attached is the strategy report for {company_name}.\n\nDo you have 10–15 minutes this week to walk through it?\n\n"
        }

    body = _clean_email_body(result["body"], company_name)
    for sig in ["\n\nBest", "\n\nRegards", "\nBest", "\nRegards"]:
        if sig in body:
            body = body[:body.find(sig)]
            break
    body = body.rstrip()
    # LinkedIn logo image with Solhod text (not link)
    linkedin_signature = """Best Regards,
Solhud Team,
<img src="https://upload.wikimedia.org/wikipedia/commons/c/ca/LinkedIn_logo_initials.png" width="16" height="16" style="vertical-align: middle;"> Solhod"""
    body += "\n\n" + linkedin_signature
    result["body"] = body
    return result


def is_interested(client: Groq, email_body: str) -> bool:
    prompt = f"""Is this person interested in a call, demo, or more info?
Also detect positive Urdu: "Bilkul", "Zaroor", "Haan", "Ji haan".
REPLY: {email_body[:2000]}
JSON only: {{"interested": true}} or {{"interested": false}}"""
    response_text = _call_groq(client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={"interested": False})
    return result.get("interested", False)


def _call_groq(client: Groq, prompt: str, retries: int = 2, json_mode: bool = False) -> Optional[str]:
    for model in [PRIMARY_MODEL, FALLBACK_MODEL]:
        kwargs = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.65,
            "max_tokens": 2048,
        }
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
            if "JSON" not in prompt:
                kwargs["messages"][0]["content"] += "\nRespond with ONLY valid JSON."

        for attempt in range(retries):
            try:
                response = client.chat.completions.create(**kwargs)
                return response.choices[0].message.content.strip()
            except Exception as e:
                err = str(e).lower()
                if "rate limit" in err or "429" in err or "tokens" in err:
                    logger.warning(f"Rate limit on {model}. Trying fallback...")
                    break
                wait = (attempt + 1) * 2
                logger.warning(f"Groq {model} attempt {attempt+1} failed: {e}. Retry in {wait}s...")
                if attempt < retries - 1:
                    time.sleep(wait)
    return None


def _parse_json_response(response: str, fallback):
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
        if isinstance(data, dict) and len(data) == 1:
            k = list(data.keys())[0]
            if k in ("json", "response", "result", "data") and isinstance(data[k], dict):
                return data[k]
        return data
    except json.JSONDecodeError:
        try:
            s, e = cleaned.find("{"), cleaned.rfind("}")
            if s != -1 and e != -1:
                return json.loads(cleaned[s:e+1])
        except Exception:
            pass
        return fallback
