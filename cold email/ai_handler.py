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
11. Temperature lowered to 0.3 for strict rule-following
12. Comprehensive error string detection
13. All banned phrases caught including "cutting-edge", "assisted a leading"
14. "noticed that" pattern fully removed
15. Newline-based sentence splitting for better banned phrase removal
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
YOU MUST FOLLOW EVERY SINGLE RULE BELOW.
BREAKING ANY RULE = EMAIL GETS DELETED.
══════════════════════════════════════════

RULE 1 ⛔ NEVER USE THE PROSPECT'S COMPANY NAME IN CASE STUDY
❌ WRONG: "We helped Hanif Jewellers automate inventory" → This implies FRAUD
❌ WRONG: "We assisted Aadil Hospital to reduce errors"
✅ RIGHT: "We helped a similar jewelry retailer"
✅ RIGHT: "A similar hospital addressed this recently"

RULE 2 ⛔ ZERO REPETITION — ONE FACT, ONE TIME ONLY
❌ WRONG:
  Line 1: "stores in Lahore, Islamabad, Dubai"
  Line 2: "flagship locations across Lahore, Islamabad, Dubai"
  → SAME FACT TWICE. DELETE Line 2.
✅ RIGHT: Each sentence must add brand NEW information

RULE 3 ⛔ THESE PHRASES ARE 100% BANNED — NEVER WRITE THEM
❌ "unique operational challenges"
❌ "operational challenges"
❌ "streamline operations" / "streamline your operations"
❌ "efficiency gains" / "improve efficiency"
❌ "cutting-edge" / "state-of-the-art"
❌ "innovative solutions" / "industry leader"
❌ "leveraging AI"
❌ "As a leading Retail" (wrong grammar — missing noun)
❌ "As a leading Healthcare" (wrong grammar — missing noun)
❌ "As a leading Manufacturing" (wrong grammar — missing noun)
❌ "I'm reaching out to [Company Name]"
❌ "I noticed that As a leading"
❌ "and noticed that"
❌ "no commitment required"
❌ "free audit" / "process audit" / "complimentary audit"
❌ "you face unique" / "you face operational"
❌ "leading provider" / "leading healthcare provider" in case study
❌ "we assisted a leading"
❌ "pain points" / "value proposition" / "synergy"
❌ "digital transformation" / "game changer"

RULE 4 ⛔ NO INVENTED NUMBERS — EVER
❌ WRONG: "10% errors in medical records" — how do you know this?
❌ WRONG: "25% reduction in 3 months" — where is your proof?
❌ WRONG: "7% reduction in errors" — invented
✅ RIGHT: "errors dropped noticeably" or "accuracy improved significantly"
✅ RIGHT: Only use numbers that appear WORD FOR WORD in the research data

RULE 5 ⛔ PREMIUM BRANDS = PREMIUM LANGUAGE ONLY
For: hospitals, healthcare, jewelry, luxury, banks, law firms
❌ NEVER: "free audit", "quick call", "no commitment", "quick audit session"
✅ ALWAYS: "exclusive consultation", "private walkthrough", "confidential session"

For standard: retail, textile, logistics, food
✅ OK: "15-minute call", "quick demo", "short walkthrough"

RULE 6 ⛔ CORRECT GRAMMAR — ALWAYS USE FULL BUSINESS DESCRIPTION
❌ "As a leading Retail in Lahore" → missing word
✅ "As a leading retail chain in Lahore"
❌ "As a leading Healthcare in Pakistan" → missing word
✅ "As a leading healthcare provider in Pakistan"
❌ "As a leading Healthcare Services in Lahore" → still sounds corporate
✅ "As one of Lahore's established hospitals"
FORMULA: Always complete the phrase with a proper noun

RULE 7 ⛔ CORRECT AUDIENCE TERMINOLOGY
Hospitals/Clinics → "patients" (NEVER "businesses", "customers", "clients")
Schools/Universities → "students" (NEVER "clients")
Retail stores → "customers" or "shoppers"
B2B companies → "clients" or "businesses"

RULE 8 ⛔ KEEP IT SHORT — MAXIMUM 6 LINES TOTAL
Long email = obviously AI-generated. Short = Human-written.
If your email is more than 100 words, you have failed.

RULE 9 ⛔ HUMAN OPENING — NOT CORPORATE ROBOT LANGUAGE
❌ WRONG: "I've been deeply impressed by your world-class facilities"
❌ WRONG: "I've been impressed by your cutting-edge treatment programs"
✅ RIGHT: "Your hospital's name keeps coming up when I talk to people in Lahore."
✅ RIGHT: "Noticed your setup — solid operation for the area."
✅ RIGHT: "Came across your work online — impressive scale."

RULE 10 ⛔ ONE CTA ONLY — NEVER TWO OR THREE
❌ "Reply to this email, visit our website, or book a call"
✅ "Worth a private 15-minute session this week?" (for premium brands)
✅ "Worth a quick call this week?" (for standard brands)

══════════════════════════════════════════
PERFECT EMAIL EXAMPLE FOR HOSPITAL:
══════════════════════════════════════════
Subject: Patient records — quick question

Dear Mr. Nasir,

Your hospital's reputation in Lahore is well known.

At this scale, managing patient records manually puts real pressure on your admin team — and even small errors can affect care quality.

A similar hospital automated this last year. Admin workload dropped, staff had more time for patients.

Would you be open to a private 15-minute session to explore this?

Best Regards,
Solhud Team

Notice:
✅ No "cutting-edge"
✅ No "unique operational challenges"
✅ No repeat of hospital info
✅ No fake numbers
✅ "A similar hospital" NOT "We helped Aadil Hospital"
✅ One CTA only
✅ Under 80 words
"""


def identify_faults_and_solutions(client: Groq, company_name: str, research_data: str, industry: str = "") -> List[Dict]:
    safe_research = (research_data[:6000] + "...") if len(research_data) > 6000 else research_data
    industry_lower = industry.lower() if industry else ""

    if any(w in industry_lower for w in ["hospital", "healthcare", "medical", "clinic"]):
        guidance = "Focus on: appointment scheduling delays, patient record admin burden, manual billing errors, staff time on paperwork"
    elif any(w in industry_lower for w in ["school", "education", "university"]):
        guidance = "Focus on: manual enrollment, paper attendance, parent communication gaps, manual grading"
    elif any(w in industry_lower for w in ["textile", "manufacturing", "factory"]):
        guidance = "Focus on: manual inventory tracking, paper production records, supplier coordination, quality checks"
    elif any(w in industry_lower for w in ["jewelry", "jewellery", "luxury"]):
        guidance = "Focus on: multi-store inventory sync, stock discrepancies, customer purchase history, manual reorder"
    elif any(w in industry_lower for w in ["retail", "store"]):
        guidance = "Focus on: inventory stockouts, multi-location stock sync, manual reporting, reorder delays"
    else:
        guidance = "Focus on: manual data entry errors, document management, automated reporting gaps, customer follow-up"

    prompt = f"""You are a business automation specialist. Analyze research about "{company_name}" ({industry}).

{guidance}

STRICT RULES:
- Only identify problems REASONABLE for this industry type
- NEVER invent specific numbers like "30-minute delay" or "10% error rate"
- NEVER use fake metrics unless they appear word-for-word in the research

RESEARCH:
{safe_research}

Respond ONLY with valid JSON — no preamble, no explanation:
{{"faults": [{{"industry": "Healthcare", "fault": "Manual patient appointment reminders causing no-shows", "solution": "Automated SMS/WhatsApp reminders cut no-shows significantly", "service_pitch": "We can automate reminders so staff focus on care, not calls."}}]}}"""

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
                   industry: str = "", sender_name: str = "", sender_company: str = "Solhud",
                   sender_phone: str = "", sender_linkedin: str = "https://www.linkedin.com/company/solhud",
                   research_data: str = "") -> Dict:

    contact_name = contact_name.strip().title()
    fault_1 = faults_and_solutions[0].get("fault", "manual workflow issues") if faults_and_solutions else "manual workflow issues"
    industry_label = faults_and_solutions[0].get("industry", industry) if faults_and_solutions else (industry or "business")
    is_premium = _is_premium_brand(industry_label)
    
    # Step 0: Validate research data first - check if it contains useful information
    research_is_valid = _validate_research_data(research_data, company_name)
    safe_research = research_data[:5000] if research_is_valid else ""

    # Step 1: Extract verified company facts only (only if research is valid)
    business_type = industry_label
    location = "Pakistan"
    key_fact = ""
    scale = ""
    customers_type = "clients"
    notable_achievement = ""
    
    if research_is_valid and safe_research:
        extraction_prompt = f"""Extract ONLY verified facts from research about {company_name}.
DO NOT invent anything. If a field is not in research, return empty string "".

RESEARCH:
{safe_research}

Respond ONLY with valid JSON — no preamble:
{{
  "business_type": "full description e.g. luxury jewelry retailer OR teaching hospital OR textile manufacturer",
  "location": "primary city if mentioned, else Pakistan",
  "key_fact": "one specific verified fact about them OR empty string",
  "scale": "e.g. 9 stores / 670 beds / 14000 employees OR empty string",
  "customers_type": "patients OR students OR customers OR clients — pick correct one",
  "notable_achievement": "verified certification or award OR empty string"
}}"""

        raw_details = _call_groq(client, extraction_prompt, json_mode=True)
        details = _parse_json_response(raw_details, fallback={}) if raw_details else {}

        business_type = details.get("business_type", industry_label) or industry_label
        location = details.get("location", "Pakistan") or "Pakistan"
        key_fact = details.get("key_fact", "") or ""
        scale = details.get("scale", "") or ""
        customers_type = details.get("customers_type", "clients") or "clients"
        notable_achievement = details.get("notable_achievement", "") or ""

        # Clean any error words from extracted fields
        error_words = ["unknown", "unable", "n/a", "not available", "null", "none",
                       "not mentioned", "not found", "no information", "cannot", "not in research",
                       "could not", "unavailable", "error", "failed"]
        for err in error_words:
            if err in key_fact.lower(): key_fact = ""
            if err in scale.lower(): scale = ""
            if err in notable_achievement.lower(): notable_achievement = ""
            if err in business_type.lower(): business_type = industry_label
            if err in location.lower(): location = "Pakistan"

    # Step 2: Set CTA based on brand type
    if is_premium:
        cta = "Would you be open to a private 15-minute consultation this week?"
    else:
        cta = "Worth a quick 15-minute call this week?"

    # Step 3: Build verified facts string - ONLY truly verified facts
    verified_facts = []
    if key_fact and len(key_fact) > 10 and not _contains_error_words(key_fact):
        verified_facts.append(key_fact)
    if scale and len(scale) > 2 and not _contains_error_words(scale):
        verified_facts.append(f"Scale: {scale}")
    if notable_achievement and len(notable_achievement) > 10 and not _contains_error_words(notable_achievement):
        verified_facts.append(notable_achievement)
    
    # Build opening line based on available verified facts
    if verified_facts:
        opening_context = f"Use this verified fact in opening: {verified_facts[0]}"
    else:
        opening_context = f"No verified facts available. Write a simple, casual opening about {company_name} being a {business_type} in {location}. Do NOT invent any details."

    facts_str = "\n".join(verified_facts) if verified_facts else "No verified facts available - use general industry knowledge only."

    # Step 4: Generate email with strict rules enforced
    email_prompt = f"""Write a personal B2B cold email. You are a human professional, NOT a marketing robot.

{EMAIL_WRITING_RULES}

══════════════════════════════════════════
PERFECT EMAIL TEMPLATE TO FOLLOW:
══════════════════════════════════════════
Subject: Quick question

Dear Mr. [Name],

[Company]'s presence across [verified locations from research] is truly remarkable — but [specific problem related to their industry] creates [business impact].

We helped a similar [industry type] automate their [process]:
✅ [Benefit 1 - no fake numbers]
✅ [Benefit 2 - no fake numbers]
— all within [timeframe].

I'd love to offer an exclusive 15-minute consultation to review your process — completely confidential.

Would you be open to a private session this week?

Best Regards,
Solhud Team

══════════════════════════════════════════
YOUR TASK:
══════════════════════════════════════════
Company: {company_name}
Contact: Mr. {contact_name}
Business: {business_type} in {location}
Their customers are called: {customers_type}
Main problem to address: {fault_1}
Is this a premium brand: {is_premium}
CTA to use: {cta}

{opening_context}

VERIFIED FACTS ONLY — use these, do not invent others:
{facts_str}

WRITE THE EMAIL NOW following the template above:
Line 1: "Dear Mr. {contact_name},"
Line 2: Opening about {company_name} with verified fact (locations, scale, etc.) — then "but [problem] creates [impact]"
Line 3: Blank line
Line 4: "We helped a similar [industry] [action]:"
Line 5: "✅ [benefit 1 - realistic, no fake numbers]"
Line 6: "✅ [benefit 2 - realistic, no fake numbers]"
Line 7: "— all within [realistic timeframe]."
Line 8: Blank line
Line 9: "I'd love to offer an exclusive 15-minute consultation to review your process — completely confidential."
Line 10: Blank line
Line 11: {cta}
Line 12: Blank line
Line 13: "Best Regards,"
Line 14: "Solhud Team"

IMPORTANT: Use ✅ checkmarks in the benefits section!

Total email must be UNDER 120 words.

Respond with ONLY valid JSON:
{{"subject": "subject under 8 words", "body": "Dear Mr. {contact_name},\\n\\n[email body here]"}}"""

    response_text = _call_groq(client, email_prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    # Fallback if AI fails
    if not result or "subject" not in result or "body" not in result:
        result = {
            "subject": f"Quick question — {company_name}",
            "body": (
                f"Dear Mr. {contact_name},\n\n"
                f"Came across {company_name} — solid {business_type} in {location}.\n\n"
                f"One thing that usually affects businesses at this scale: {fault_1.lower()}.\n\n"
                f"A similar {business_type} addressed this recently. Results were noticeable.\n\n"
                f"{cta}"
            )
        }

    # Step 5: Post-process to catch any remaining issues
    body = _clean_email_body(result["body"], company_name, business_type)

    # Step 6: Remove any AI-generated signature block
    for sig in ["\n\nBest", "\n\nRegards", "\n\nSincerely", "\nBest,", "\nRegards,", "\nSincerely,"]:
        if sig in body:
            body = body[:body.find(sig)]
            break

    body = body.rstrip()

    # Step 7: Add professional signature with LinkedIn logo (NO link - just logo + Solhod text)
    linkedin_signature = (
        "Best Regards,\n"
        "Solhud Team,\n"
        '<img src="https://upload.wikimedia.org/wikipedia/commons/c/ca/LinkedIn_logo_initials.png" '
        'width="16" height="16" style="vertical-align: middle;"> Solhod'
    )
    body += "\n\n" + linkedin_signature

    result["body"] = body
    result["subject"] = _clean_subject(result.get("subject", f"Quick question — {company_name}"), company_name)
    return result


def _validate_research_data(research_data: str, company_name: str) -> bool:
    """
    Validate that research data contains actual useful information about the company.
    Returns False if research is empty, contains error messages, or has no real data.
    """
    if not research_data or len(research_data.strip()) < 50:
        return False
    
    research_lower = research_data.lower()
    
    # Check for error indicators
    error_indicators = [
        "no detailed information found",
        "search error",
        "research failed",
        "api key missing",
        "no fallback search",
        "could not find",
        "no results found",
        "0 results",
        "failed to retrieve",
        "unable to retrieve",
        "no information available",
        "no data available",
        "information not found",
    ]
    
    for indicator in error_indicators:
        if indicator in research_lower:
            return False
    
    # Check if company name appears in research (basic validation)
    if company_name.lower() not in research_lower:
        # Company name not in research - might be wrong data
        # But don't reject outright, just note it
        pass
    
    # Check for actual content markers (URLs, specific details)
    has_urls = "http" in research_lower or "www." in research_lower
    has_content_markers = any([
        "source" in research_lower,
        "content:" in research_lower,
        "summary:" in research_lower,
        company_name.lower() in research_lower,
    ])
    
    return has_urls or has_content_markers


def _contains_error_words(text: str) -> bool:
    """Check if text contains error/no-data indicator words."""
    if not text:
        return True
    
    error_words = [
        "unknown", "unable", "n/a", "not available", "null", "none",
        "not mentioned", "not found", "no information", "cannot",
        "could not", "unavailable", "error", "failed", "no data",
        "doesn't exist", "does not exist", "not applicable"
    ]
    
    text_lower = text.lower()
    return any(err in text_lower for err in error_words)


def _clean_subject(subject: str, company_name: str = "") -> str:
    """Remove AI-sounding corporate words from subject line."""
    bad_words = [
        "revolutionize", "transform", "leverage", "unlock potential",
        "boost your", "maximize", "skyrocket", "cutting-edge",
        "innovative", "streamline", "efficiency"
    ]
    for bad in bad_words:
        if bad.lower() in subject.lower():
            return f"Quick question — {company_name}" if company_name else "Quick question"
    return subject[:60]


def _remove_banned_sentences(body: str, banned_phrases: list) -> str:
    """
    Remove sentences containing banned phrases.
    Splits on both period+space AND newlines for thorough cleaning.
    """
    for phrase in banned_phrases:
        if phrase.lower() in body.lower():
            # Split on newlines first
            lines = body.split("\n")
            lines = [ln for ln in lines if phrase.lower() not in ln.lower()]
            body = "\n".join(lines)

            # Also split on period+space
            parts = body.split(". ")
            parts = [p for p in parts if phrase.lower() not in p.lower()]
            body = ". ".join(parts)
    return body


def _clean_email_body(body: str, company_name: str = "", business_type: str = "") -> str:
    """
    Comprehensive post-processing to remove all AI artifacts:
    - Fraud case studies using target company name
    - Error/system messages
    - Slash industry names
    - Bad grammar patterns
    - All banned phrases
    - Duplicate sentences
    - Corporate robot language
    """
    industry_hint = business_type.split()[0].lower() if business_type else "business"

    # ── FIX 1: Fraud fix — "We helped/assisted [Target Company]" ──
    if company_name:
        fraud_patterns = [
            rf"We(?:'ve| have) helped {re.escape(company_name)}\b",
            rf"We(?:'ve| have) worked with {re.escape(company_name)}\b",
            rf"We(?:'ve| have) assisted {re.escape(company_name)}\b",
            rf"We assisted {re.escape(company_name)}\b",
            rf"helped {re.escape(company_name)} to\b",
        ]
        for pat in fraud_patterns:
            body = re.sub(pat, f"We helped a similar {industry_hint}", body, flags=re.IGNORECASE)

    # Generic "We helped/assisted [Any Capitalized Company Name]" pattern
    body = re.sub(
        r"We(?:'ve| have)?\s+(?:helped|assisted|worked with)\s+([A-Z][a-zA-Z\s&'-]{2,35})\s+"
        r"(?:to\s+)?(?:automate|improve|streamline|reduce|increase|fix|solve|address|implement)",
        f"We helped a similar {industry_hint}",
        body, flags=re.IGNORECASE
    )
    # "assisted a leading [industry]" pattern
    body = re.sub(
        r"(?:We|I)\s+assisted\s+a\s+leading\s+[a-zA-Z\s]+(?:provider|facility|chain|company|firm|hospital|retailer)",
        f"We helped a similar {industry_hint}",
        body, flags=re.IGNORECASE
    )

    # ── FIX 2: Error/system messages — comprehensive list ──
    error_strings = [
        "Unknown, unable to retrieve information",
        "unable to retrieve information",
        "No information available about this company",
        "no information available",
        "information not available",
        "data not available",
        "unable to retrieve",
        "Not available",
        "No notable facts",
        "no notable facts",
        "No specific facts",
        "no specific facts",
        "Could not determine a notable fact",
        "could not determine a notable fact",
        "could not determine",
        "N/A —", "— N/A",
        "null", "None found", "None available",
        "Error:", "error:",
        "DO NOT MAKE UP",
        "I cannot",
        "I'm unable", "I am unable",
        "[Company Name]", "[Industry]", "[Location]", "[Your Name]",
        "RESEARCH DATA:", "SOURCE 1:", "SOURCE 2:", "SOURCE 3:",
        "not mentioned in research",
        "not found in research",
        "could not be verified",
        "cannot be verified",
        "information unavailable",
        "no data found",
    ]
    for err in error_strings:
        if err.lower() in body.lower():
            lines = body.split("\n")
            lines = [ln for ln in lines if err.lower() not in ln.lower()]
            body = "\n".join(lines)
            parts = body.split(". ")
            body = ". ".join(p for p in parts if err.lower() not in p.lower())

    # ── FIX 3: Slash industry names — unprofessional ──
    slash_fixes = [
        ("Healthcare/Hospital", "healthcare provider"),
        ("Hospital/Healthcare", "healthcare provider"),
        ("Healthcare / Hospital", "healthcare provider"),
        ("Hospital / Healthcare", "healthcare provider"),
        ("Retail/Manufacturing", "retail business"),
        ("Education/School", "educational institution"),
        ("School/Education", "educational institution"),
        ("Automotive/Manufacturing", "automotive manufacturer"),
        ("Automotive / Manufacturing", "automotive manufacturer"),
        ("Textile/Manufacturing", "textile manufacturer"),
        ("Textile / Manufacturing", "textile manufacturer"),
        ("IT/Software", "technology company"),
        ("IT / Software", "technology company"),
        ("Healthcare Services", "healthcare provider"),
    ]
    for wrong, right in slash_fixes:
        body = body.replace(wrong, right)

    # ── FIX 4: Grammar — "As a leading X" missing noun ──
    grammar_patterns = [
        (r"As a leading Retail\b(?! chain| brand| store| business)", "As a leading retail chain"),
        (r"As a leading Healthcare\b(?! provider| facility| system)", "As a leading healthcare provider"),
        (r"As a leading Healthcare Services\b", "As a leading healthcare provider"),
        (r"As a leading Hospital\b(?! network| group| system)", "As a leading hospital"),
        (r"As a leading Medical\b(?! center| facility| group)", "As a leading medical center"),
        (r"As a leading Automotive Manufacturing\b", "As a leading automotive manufacturer"),
        (r"As a leading Manufacturing\b(?! company| firm| group)", "As a leading manufacturer"),
        (r"As a leading Textile\b(?! manufacturer| company| mill)", "As a leading textile manufacturer"),
        (r"As a leading Education\b(?! institution| provider| group)", "As a leading educational institution"),
        (r"As a leading Jewelry\b(?! retailer| brand| house)", "As a leading jewelry retailer"),
        (r"As a leading Jewellery\b(?! retailer| brand| house)", "As a leading jewellery retailer"),
        (r"As a leading Logistics\b(?! company| firm| provider)", "As a leading logistics company"),
        (r"As a leading IT\b(?! company| firm| provider)", "As a leading technology company"),
        (r"As a leading Services\b", "As a leading service provider"),
    ]
    for pattern, replacement in grammar_patterns:
        body = re.sub(pattern, replacement, body, flags=re.IGNORECASE)

    # ── FIX 5: All banned phrases — remove entire sentence/line ──
    banned = [
        # Generic corporate phrases
        "unique operational challenges",
        "operational challenges",
        "streamline your operations",
        "streamline operations",
        "creating inefficiencies",
        "creates inefficiencies",
        "creates errors and delays",
        "leveraging AI",
        "cutting-edge",
        "state-of-the-art",
        "innovative solutions",
        "industry leader",
        "leading provider",
        "assisted a leading",
        "I'm reaching out to",
        "I am reaching out to",
        # Audit/offer phrases
        "free audit",
        "process audit",
        "complimentary audit",
        "efficiency check",
        "quick audit session",
        "audit session",
        "no commitment required",
        # More generic AI phrases
        "operational inefficiencies",
        "manual bottlenecks",
        "workflow bottlenecks",
        "improve efficiency",
        "efficiency gains",
        "optimize your",
        "pain points",
        "value proposition",
        "digital transformation",
        "game changer",
        "paradigm shift",
        "best practices",
        "synergy",
        # Pattern phrases
        "I noticed that As a leading",
        "noticed that As a",
        "and noticed that",
        "you face unique",
        "you face operational",
        "face unique challenges",
        # Research leak phrases
        "Known for its",
        "known for its clinical",
        "research collaborations with international",
    ]
    body = _remove_banned_sentences(body, banned)

    # ── FIX 6: Replace audit words with premium equivalents ──
    body = re.sub(r"\bfree audit\b", "exclusive consultation", body, flags=re.IGNORECASE)
    body = re.sub(r"\bFree Audit\b", "Exclusive Consultation", body, flags=re.IGNORECASE)
    body = re.sub(r"\bcomplimentary audit\b", "exclusive consultation", body, flags=re.IGNORECASE)
    body = re.sub(r"\bquick audit session\b", "15-minute consultation", body, flags=re.IGNORECASE)
    body = re.sub(r"\baudit session\b", "consultation", body, flags=re.IGNORECASE)

    # ── FIX 7: Remove duplicate sentences ──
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

    # ── FIX 8: Fix "I'm reaching out to [Company]" opener ──
    body = re.sub(
        r"I(?:'m| am) reaching out to [A-Z][a-zA-Z\s&'-]+[,.]",
        "I came across your company recently.",
        body
    )

    # ── FIX 9: Remove "I've been impressed by" corporate opener ──
    body = re.sub(
        r"I(?:'ve| have) been (?:deeply |greatly |very )?impressed by [^.]+\.",
        "",
        body
    )
    body = re.sub(
        r"I(?:'ve| have) been (?:following|admiring|observing) [^.]+\.",
        "",
        body
    )

    # ── FIX 10: Remove "and noticed that" connector ──
    body = re.sub(r"\s+and noticed that\s+", " ", body)
    body = re.sub(r"\s+and I noticed that\s+", " ", body)

    # ── FIX 11: Clean whitespace ──
    body = re.sub(r' {2,}', ' ', body)
    body = re.sub(r'\n{3,}', '\n\n', body)
    body = body.strip()

    return body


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

Rules:
- Under 50 words total body
- One soft CTA only
- No "free audit", no "unique challenges", no corporate phrases
- Sound like a real person

JSON only: {{"subject": "Re: {company_name}", "body": "Dear Mr. {contact_name},\\n\\n[body]"}}"""

    response_text = _call_groq(client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result or "body" not in result:
        result = {
            "subject": f"Re: {company_name} — following up",
            "body": (
                f"Dear Mr. {contact_name},\n\n"
                f"Just circling back on my previous note.\n\n"
                f"Still worth a 15-minute call if the timing works?\n\n"
            )
        }

    body = _clean_email_body(result["body"], company_name)
    for sig in ["\n\nBest", "\n\nRegards", "\nBest,", "\nRegards,"]:
        if sig in body:
            body = body[:body.find(sig)]
            break
    body = body.rstrip()
    # LinkedIn logo image with Solhod text (NO link - just logo + text)
    linkedin_signature = (
        "\n\nBest Regards,\n"
        "Solhud Team,\n"
        '<img src="https://upload.wikimedia.org/wikipedia/commons/c/ca/LinkedIn_logo_initials.png" '
        'width="16" height="16" style="vertical-align: middle;"> Solhod'
    )
    body += linkedin_signature
    result["body"] = body
    return result


def generate_asset_email(client: Groq, company_name: str, contact_name: str,
                         sender_name: str = "", sender_company: str = "Solhud",
                         sender_phone: str = "", sender_linkedin: str = "https://www.linkedin.com/company/solhud") -> Dict:
    prompt = f"""Write a brief friendly email to {contact_name} at {company_name} delivering their strategy report.
Under 60 words. Professional but warm. One CTA only.
No corporate phrases. Sound like a real person.
JSON only: {{"subject": "As promised: Strategy Report for {company_name}", "body": "Dear Mr. {contact_name},\\n\\n..."}}"""

    response_text = _call_groq(client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result or "body" not in result:
        result = {
            "subject": f"As promised: Strategy Report for {company_name}",
            "body": (
                f"Dear Mr. {contact_name},\n\n"
                f"Great to hear from you. Attached is the strategy report for {company_name}.\n\n"
                f"It outlines how automation can address the key gaps we identified.\n\n"
                f"Do you have 10–15 minutes this week to walk through it together?\n\n"
            )
        }

    body = _clean_email_body(result["body"], company_name)
    for sig in ["\n\nBest", "\n\nRegards", "\nBest,", "\nRegards,"]:
        if sig in body:
            body = body[:body.find(sig)]
            break
    body = body.rstrip()
    # LinkedIn logo image with Solhod text (NO link - just logo + text)
    linkedin_signature = (
        "\n\nBest Regards,\n"
        "Solhud Team,\n"
        '<img src="https://upload.wikimedia.org/wikipedia/commons/c/ca/LinkedIn_logo_initials.png" '
        'width="16" height="16" style="vertical-align: middle;"> Solhod'
    )
    body += linkedin_signature
    result["body"] = body
    return result


def is_interested(client: Groq, email_body: str) -> bool:
    prompt = f"""Is this person interested in a call, demo, or more info?
Also detect positive Urdu expressions: "Bilkul", "Zaroor", "Haan", "Ji haan", "Submit kar dein".
REPLY: {email_body[:2000]}
JSON only: {{"interested": true}} or {{"interested": false}}"""
    response_text = _call_groq(client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={"interested": False})
    return result.get("interested", False)


def _call_groq(client: Groq, prompt: str, retries: int = 2, json_mode: bool = False) -> Optional[str]:
    """
    Call Groq API with robust fallback.
    Temperature set to 0.3 — low value forces strict rule-following.
    """
    for model in [PRIMARY_MODEL, FALLBACK_MODEL]:
        kwargs = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3,  # LOW = strict rules, no creative hallucination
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
    """Parse JSON response with robust cleaning — handles markdown fences and extra text."""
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
