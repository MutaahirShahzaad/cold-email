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
    """
    # 1. Truncate research to stay within token limits and maintain focus (~6000 chars)
    safe_research = (research_data[:6000] + "...") if len(research_data) > 6000 else research_data
    
    industry_context = f" in the {industry} industry" if industry else ""
    prompt = f"""You are a specialist in industrial automation. Based on the following research about "{company_name}"{industry_context}:

1. FIRST: Identify the CORE BUSINESS of "{company_name}". (e.g. Textiles, Manufacturing, Healthcare, or Logistics).
2. SECOND: Identify exactly 3 specific "bottlenecks" or "manual gaps" that are likely slowing them down. 

CRITICAL: Do NOT assume every company is a tech firm. If this is a manufacturing company (like Textiles), look for gaps in PRODUCTION, WASTE, or INVENTORY. Avoid generic "website UX" or "cloud infra".

RESEARCH DATA:
{safe_research}

For each gap, provide a specific AI/Automation solution and a short "service pitch".

CRITICAL: NEVER use "Strategic Audit", "Predictive Layer", "ROI Roadmap", or "Operational Intelligence" in the fault or pitch. Use simple human terms.

You MUST respond with ONLY a valid JSON object. The root object MUST have a single key "faults" whose value is an array of objects.
Each object in the array must have exactly these keys:
- "industry": a 1-2 word description (e.g., "Textile Manufacturing")
- "fault": a concise issue (e.g. "Manual fabric waste tracking") (max 10 words)
- "solution": how AI/Automation fixes it (max 15 words)
- "service_pitch": a 1-sentence human-like pitch.

Example format:
{{
  "faults": [
    {{"industry": "Textile", "fault": "Manual fabric quality inspection causing 5% reject rate", "solution": "AI vision-based defect detection on the assembly line", "service_pitch": "We can help you automate your quality control to save on raw materials."}}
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

def generate_email(client: Groq, company_name: str, contact_name: str, faults_and_solutions: List[Dict], industry: str = "", sender_name: str = "Mutahier Shahzad", sender_company: str = "Nexlab", sender_phone: str = "03224810131", sender_linkedin: str = "https://www.linkedin.com/in/mutahiershahzad/", research_data: str = "") -> Dict:
    """
    Generate a high-converting 'Killer' outreach email with personalized company research.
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
- "business_type": What type of business is this? (e.g., "Textile Manufacturing", "Retail", "Logistics")
- "location": City/location if mentioned, otherwise "Pakistan"
- "key_fact": One impressive or notable fact about this company (max 15 words)
- "scale": Company scale if mentioned (e.g., "500+ employees", "nationwide operations", or "growing business")

Example:
{{"products_services": "Manufactures cotton yarn and textile fabrics for export", "business_type": "Textile Manufacturing", "location": "Faisalabad", "key_fact": "Exporting to 15+ countries since 1995", "scale": "500+ employees"}}"""

    company_details = _call_groq(client, extraction_prompt, json_mode=True)
    parsed_details = _parse_json_response(company_details, fallback={}) if company_details else {}
    
    # Fallback values if extraction fails
    products_services = parsed_details.get("products_services", f"{industry_label} solutions")
    business_type = parsed_details.get("business_type", industry_label)
    location = parsed_details.get("location", "Pakistan")
    key_fact = parsed_details.get("key_fact", "")
    scale = parsed_details.get("scale", "")

    # Generate personalized hook based on research
    hook_prompt = f"""Based on this research about {company_name}:
{safe_research}

Their main business challenge is: {fault_1}

Write EXACTLY ONE sentence (max 25 words) that connects their specific business to this challenge.
Example: "manually tracking fabric quality across 50+ looms creates costly delays and quality risks"
Reply with ONLY the sentence, no quotes, no extra text."""

    custom_hook = _call_groq(client, hook_prompt)
    if not custom_hook:
        custom_hook = f"{fault_1} creates costly delays and quality risks"
    else:
        custom_hook = custom_hook.strip().rstrip('.')

    # Generate personalized opening line
    opening_prompt = f"""Write a personalized opening sentence (max 20 words) for a cold email to {company_name}.
Company details: {products_services}, {location}, {key_fact}

The sentence should show we've researched their company.
Example: "I've been following your impressive textile exports to European markets."
Reply with ONLY the sentence, no quotes, no extra text."""

    personalized_opening = _call_groq(client, opening_prompt)
    if not personalized_opening:
        personalized_opening = f"I've been researching {company_name}'s operations in {location}"
    else:
        personalized_opening = personalized_opening.strip().rstrip('.')

    # Subject line with personalization
    subject = f"{company_name} - 40% Efficiency Gain in 30 Days"
    
    # Generate relevant industry example using AI
    example_prompt = f"""Generate ONE brief, credible example of AI automation results for a company in "{industry_label}" industry.
    The company we're emailing: {company_name}
    Their main challenge: {fault_1}
    
    Write 1-2 lines max showing real results. Make it sound like we've worked with similar companies.
    Example format: "We helped a similar textile manufacturer automate quality tracking—30% defect reduction in 6 weeks."
    
    Reply with ONLY the example text, no quotes, no extra text."""

    relevant_example = _call_groq(client, example_prompt)
    if not relevant_example:
        relevant_example = f"We've helped similar {industry_label} firms cut manual work by 40% in 30 days."
    else:
        relevant_example = relevant_example.strip()
    
    # Build SHORT personalized email body
    research_intro = f"As a leading {business_type} in {location}"
    if key_fact:
        research_intro += f" — {key_fact}"
    
    body = (
        f"Dear Mr. {contact_name},\n\n"
        f"{personalized_opening} and noticed that {research_intro}, you face unique operational challenges.\n\n"
        f"Specifically, {custom_hook}.\n\n"
        f"{relevant_example}\n\n"
        f"I'm offering a free 15-minute audit of your current processes—no commitment required.\n\n"
        f"Would you be open to a quick audit session this week?\n\n"
        f"Best regards,\n"
        f"{sender_name}\n"
        f"{sender_company}\n"
        f"{sender_phone}\n"
        f"{sender_linkedin}"
    )

    return {"subject": subject, "body": body}

def generate_strategy_report(client: Groq, company_name: str, research_data: str) -> str:
    """
    Generate a detailed AI Implementation Roadmap (2-page strategy text) via Groq.
    """
    safe_research = research_data[:10000]
    prompt = f"""You are a Lead AI Consultant at Nexlab. Write a DETAILED "AI Strategy Proposal" for {company_name}.
    
STRUCTURE:
1. EXECUTIVE SUMMARY: A high-level overview of {company_name}'s current operations and the untapped ROI of AI.
2. CURRENT GAPS & INEFFICIENCIES: Identify 3-4 specific manual bottlenecks found in research.
3. NEXLAB SOLUTIONS: Describe how our proprietary AI workflows (Alerts, Dashboards, Automated Reminders) solve these.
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
                self.cell(0, 10, 'NEXLAB AI STRATEGY PROPOSAL', 0, 1, 'C')
                self.set_font('helvetica', 'I', 12)
                self.cell(0, 10, f'Custom Efficiency Roadmap for {company_name}', 0, 1, 'C')
                self.ln(10)

        def footer(self):
            self.set_y(-15)
            self.set_font('helvetica', 'I', 8)
            self.cell(0, 10, f'Page {self.page_no()} | Confidential AI Roadmap prepared for {company_name} | nexlab.co', 0, 0, 'C')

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

def generate_followup_email(client: Groq, company_name: str, contact_name: str, sender_name: str = "Mutahier Shahzad", sender_company: str = "Nexlab", sender_phone: str = "03224810131", sender_linkedin: str = "https://www.linkedin.com/in/mutahiershahzad/", followup_count: int = 1) -> Dict:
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

    # Ensure signature is strictly appended even if the LLM forgot it
    if "Best regards" not in result["body"] and sender_name not in result["body"]:
        result["body"] += f"\n\nBest regards,\n{sender_name}\n{sender_company}\n{sender_phone}\n{sender_linkedin}"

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

def generate_asset_email(client: Groq, company_name: str, contact_name: str, sender_name: str = "Mutahier Shahzad", sender_company: str = "Nexlab", sender_phone: str = "03224810131", sender_linkedin: str = "https://www.linkedin.com/in/mutahiershahzad/") -> Dict:
    """
    Generate the 2nd email delivering the AI asset with Nexlab branding via Groq.
    """
    prompt = f"""You are a Lead AI Strategist at Nexlab. Write a very brief, friendly follow-up email to {contact_name} at {company_name} delivering their custom "AI strategy PDF".
    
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
    
    # Ensure signature is strictly appended even if the LLM forgot it
    if "Best regards" not in result["body"] and sender_name not in result["body"]:
        result["body"] += f"\n\nBest regards,\n{sender_name}\n{sender_company}\n{sender_phone}\n{sender_linkedin}"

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