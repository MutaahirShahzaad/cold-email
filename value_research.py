"""
Value-Driven AI Outreach Research Module
Focuses on services and products research, never points out mistakes or faults.
Returns 10 AI use cases with gender-aware salutations and industry pain points.
Enforces 4-paragraph structure and 2+ AI innovations in every email.
"""

import os
import re
import logging
from groq import Groq
from research import research_company
from ai_handler import get_groq_client, get_ai_innovations_for_industry

logger = logging.getLogger(__name__)

# Industry-specific pain point library (30+ industries)
INDUSTRY_PAIN_POINTS = {
    "healthcare": ["Patient no-shows and scheduling gaps", "Manual record-keeping overload", "Insurance claim processing delays"],
    "jewelry": ["Multi-location inventory discrepancies", "High-value item security concerns", "Seasonal demand forecasting gaps"],
    "textile": ["Fabric waste and quality inconsistency", "Order fulfillment delays", "Machine downtime prediction"],
    "education": ["Student enrollment drop-offs", "Parent communication bottlenecks", "Manual grading time consumption"],
    "real estate": ["Lead follow-up inconsistency", "Property listing management overhead", "Market pricing uncertainty"],
    "banking": ["Customer onboarding friction", "Regulatory compliance overhead", "Fraud detection response time"],
    "logistics": ["Route inefficiency and fuel costs", "Delivery time window misses", "Fleet maintenance surprise costs"],
    "restaurant": ["Food waste and inventory spoilage", "Staff scheduling during peak hours", "Customer review management"],
    "hospitality": ["Booking cancellation losses", "Guest complaint resolution delays", "Seasonal staff management"],
    "legal": ["Case research time consumption", "Client billing accuracy", "Document review bottlenecks"],
    "construction": ["Project timeline overruns", "Material cost estimation errors", "Safety compliance tracking"],
    "pharmaceutical": ["Regulatory approval delays", "Supply chain coordination gaps", "Clinical trial management"],
    "automotive": ["Service booking inefficiencies", "Parts inventory management", "Customer follow-up automation"],
    "insurance": ["Claims processing backlog", "Risk assessment accuracy", "Policy renewal reminders"],
    "it services": ["Project scope creep", "Client communication gaps", "Resource allocation optimization"],
    "agriculture": ["Crop yield prediction gaps", "Supply chain coordination", "Weather-related risk management"],
    "retail": ["Stock-out occurrences", "Customer loyalty program management", "Multi-channel sales coordination"],
    "manufacturing": ["Production line bottlenecks", "Quality control consistency", "Supply chain visibility"],
    "e-commerce": ["Cart abandonment rates", "Return fraud detection", "Personalized marketing coordination"],
    "food": ["Quality control inspection gaps", "Supply chain coordination", "Shelf life prediction"],
}


def detect_gender(name: str) -> str:
    """Detect gender from a contact name for appropriate salutation."""
    name_lower = name.lower().split()[0] if name else ""
    female_indicators = [
        "aisha", "ayesha", "fatima", "sara", "sarah", "maryam", "khadija",
        "zainab", "hina", "nadia", "sana", "ruba", "laila", "amina",
        "farida", "yasmin", "saima", "nida", "rabia", "mariam", " Bushra",
        "ms.", "mrs.", "miss", "dr.", "madam",
    ]
    male_indicators = [
        "ahmed", "ali", "usman", "hassan", "hussain", "bilal", "umar",
        "osman", "tariq", "faisal", "imran", "khan", "malik", "raza",
        "asad", "farhan", "kamran", "shahid", "nadeem", "waqar",
        "mr.", "master",
    ]
    if any(ind in name_lower for ind in female_indicators):
        return "female"
    if any(ind in name_lower for ind in male_indicators):
        return "male"
    return "unknown"


def get_salutation(contact_name: str) -> str:
    """Return salutation — ALWAYS uses 'Dear Mr. [Name],' format."""
    name_parts = contact_name.strip().split() if contact_name else []
    
    # Always use "Mr." — per specification requirement
    if len(name_parts) > 1:
        last_name = name_parts[-1]
        return f"Dear Mr. {last_name},"
    elif name_parts:
        return f"Dear Mr. {name_parts[0]},"
    else:
        return "Dear Mr. There,"


def get_industry_pain_points(industry: str) -> list:
    """Return relevant pain points for the given industry."""
    industry_lower = industry.lower()
    for key, points in INDUSTRY_PAIN_POINTS.items():
        if key in industry_lower:
            return points
    return ["Manual process inefficiencies", "Data coordination gaps", "Customer response delays"]


def value_driven_research(company_name: str, industry: str = "", sender_name: str = "", sender_company: str = "SolHud") -> dict:
    """
    Perform value-driven research focusing on company services and products.
    Returns structured data with 10 AI use cases for email generation.
    """
    groq_client = get_groq_client(os.getenv("GROQ_API_KEY"))

    # Step 1: Research the company
    raw_research = research_company(company_name)

    # Step 2: AI-powered services and products analysis
    prompt = f"""You are an AI strategist. Analyze this company's services and products for a positive outreach email.

COMPANY: {company_name}
INDUSTRY: {industry}

RESEARCH DATA:
{raw_research}

══════════════════════════════════════════
YOUR TASK — PROVIDE SERVICES, PRODUCTS, AND 10 AI USE CASES:
══════════════════════════════════════════

RULES:
- Focus on services the company provides and products they offer
- Be specific and actionable
- business_type MUST describe what the company does in 5-8 words
- Return exactly 10 AI use cases relevant to their services/products

Respond ONLY with valid JSON — no preamble:
{{
  "business_type": "what this company does in 5-8 words — REQUIRED",
  "services": "services this company provides (comma-separated)",
  "products": "products this company offers (comma-separated)",
  "ai_use_case_1": "AI use case relevant to their services/products",
  "ai_use_case_2": "AI use case relevant to their services/products",
  "ai_use_case_3": "AI use case relevant to their services/products",
  "ai_use_case_4": "AI use case relevant to their services/products",
  "ai_use_case_5": "AI use case relevant to their services/products",
  "ai_use_case_6": "AI use case relevant to their services/products",
  "ai_use_case_7": "AI use case relevant to their services/products",
  "ai_use_case_8": "AI use case relevant to their services/products",
  "ai_use_case_9": "AI use case relevant to their services/products",
  "ai_use_case_10": "AI use case relevant to their services/products",
  "key_fact": "combined insight about company + AI opportunity"
}}"""

    from ai_handler import _call_groq, _parse_json_response

    response_text = _call_groq(groq_client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result:
        logger.warning(f"Value research failed for {company_name}, using fallback")
        result = {
            "business_type": f"{industry} company with market presence" if industry else "established business in the industry",
            "services": "Consulting and advisory services",
            "products": "Industry-specific solutions",
            "ai_use_case_1": "Automated workflow systems",
            "ai_use_case_2": "Smart data analytics",
            "ai_use_case_3": "Customer segmentation AI",
            "ai_use_case_4": "Predictive maintenance AI",
            "ai_use_case_5": "Automated reporting systems",
            "ai_use_case_6": "Inventory optimization AI",
            "ai_use_case_7": "Demand forecasting AI",
            "ai_use_case_8": "Quality control automation",
            "ai_use_case_9": "Customer feedback analysis AI",
            "ai_use_case_10": "Resource allocation optimization AI",
            "key_fact": "Established company with opportunity for AI-driven process improvements"
        }

    return result


def generate_value_driven_email(company_name: str, contact_name: str, industry: str = "",
                                 sender_name: str = "", sender_company: str = "SolHud",
                                 sender_phone: str = "", sender_linkedin: str = "") -> dict:
    """
    Generate a positive, value-driven outreach email using services/products research.
    Uses gender detection for salutations and targets 60-70 words.
    Enforces 4-paragraph structure and 5-7 AI innovations.
    CRITICAL: Detects actual industry — NEVER defaults to "Business"
    """
    groq_client = get_groq_client(os.getenv("GROQ_API_KEY"))
    research_data = value_driven_research(company_name, industry, sender_name, sender_company)

    # CRITICAL: Detect ACTUAL industry — NEVER use "Business"
    industry_label = industry if (industry and industry.lower() != "business") else ""
    
    # Detect industry from company name keywords
    company_name_lower = company_name.lower()
    if not industry_label:
        if any(w in company_name_lower for w in ["textile", "garment", "leather", "apparel", "fashion"]):
            industry_label = "Textile"
        elif any(w in company_name_lower for w in ["hospital", "clinic", "healthcare", "medical", "dental"]):
            industry_label = "Healthcare"
        elif any(w in company_name_lower for w in ["school", "college", "university", "academy", "education"]):
            industry_label = "Education"
        elif any(w in company_name_lower for w in ["bank", "finance", "investment", "capital"]):
            industry_label = "Banking"
        elif any(w in company_name_lower for w in ["jewel", "jewellery", "luxury", "watches"]):
            industry_label = "Jewelry"
        elif any(w in company_name_lower for w in ["motor", "auto", "car", "vehicle"]):
            industry_label = "Automotive"
        elif any(w in company_name_lower for w in ["hotel", "resort", "hospitality", "inn"]):
            industry_label = "Hospitality"
        elif any(w in company_name_lower for w in ["logistic", "delivery", "courier", "shipping"]):
            industry_label = "Logistics"
        elif any(w in company_name_lower for w in ["food", "restaurant", "cafe", "catering"]):
            industry_label = "Food"
        elif any(w in company_name_lower for w in ["real estate", "property", "builder", "developer"]):
            industry_label = "Real Estate"
        elif any(w in company_name_lower for w in ["manufacturing", "factory", "mill", "plant"]):
            industry_label = "Manufacturing"
        elif any(w in company_name_lower for w in ["retail", "store", "shop", "mart"]):
            industry_label = "Retail"
        else:
            industry_label = "Manufacturing"  # Default fallback (not "Business")
    
    # Also detect industry from research data if still unclear
    if not industry_label or industry_label.lower() == "business":
        research_lower = str(research_data).lower()
        if any(w in research_lower for w in ["textile", "garment", "leather", "apparel"]):
            industry_label = "Textile"
        elif any(w in research_lower for w in ["hospital", "clinic", "healthcare", "medical"]):
            industry_label = "Healthcare"
        elif any(w in research_lower for w in ["school", "college", "university", "education"]):
            industry_label = "Education"
        elif any(w in research_lower for w in ["bank", "finance", "investment"]):
            industry_label = "Banking"
        elif any(w in research_lower for w in ["jewel", "luxury", "watches"]):
            industry_label = "Jewelry"
        elif any(w in research_lower for w in ["hotel", "resort", "hospitality"]):
            industry_label = "Hospitality"
        elif any(w in research_lower for w in ["logistic", "delivery", "courier"]):
            industry_label = "Logistics"
        elif any(w in research_lower for w in ["food", "restaurant"]):
            industry_label = "Food"
        elif any(w in research_lower for w in ["manufactur", "factory", "mill"]):
            industry_label = "Manufacturing"
        else:
            industry_label = "Manufacturing"  # Final fallback (never "Business")

    business_type = research_data.get("business_type", industry_label or "established business")
    services = research_data.get("services", "")
    products = research_data.get("products", "")
    key_fact = research_data.get("key_fact", "")

    # Collect 10 AI use cases
    ai_use_cases = []
    for i in range(1, 11):
        uc = research_data.get(f"ai_use_case_{i}", "")
        if uc:
            ai_use_cases.append(uc)
    
    # Get AI innovations from industry table (MANDATORY - 5-7 must be included)
    ai_innovations = get_ai_innovations_for_industry(industry_label, count=7)
    if not ai_innovations or len(ai_innovations) == 0:
        ai_innovations = ai_use_cases[:7] if ai_use_cases else ["automated workflow systems", "smart data analytics", "predictive analytics", "quality control automation", "inventory optimization", "customer segmentation AI", "demand forecasting"]

    # Use industry pain points library
    pain_points = get_industry_pain_points(industry_label)

    # Gender-aware salutation
    salutation = get_salutation(contact_name)

    use_cases_str = ", ".join(ai_innovations[:5]) if ai_innovations else "automated workflow systems"
    
    # Get individual AI innovations for bullet points
    ai_1 = ai_innovations[0] if len(ai_innovations) > 0 else "automated workflow systems"
    ai_2 = ai_innovations[1] if len(ai_innovations) > 1 else "smart data analytics"
    ai_3 = ai_innovations[2] if len(ai_innovations) > 2 else "predictive analytics"
    ai_4 = ai_innovations[3] if len(ai_innovations) > 3 else "quality control automation"
    ai_5 = ai_innovations[4] if len(ai_innovations) > 4 else "inventory optimization"

    prompt = f"""Write a SHORT, positive B2B outreach email for {company_name}. TARGET: 60-70 WORDS.

══════════════════════════════════════════
EXACT 4-PARAGRAPH STRUCTURE (MANDATORY):
══════════════════════════════════════════

PARAGRAPH 1 — Company Introduction (2-2.5 lines — include specific research details):
"I came across {company_name} and was impressed by your work in the {industry_label} sector. Your focus on {services} and {products} shows real dedication to quality."
**RULE: Include specific company details — show you did your research**

PARAGRAPH 2 — AI Innovations as BULLET POINTS (5 top industry-specific AI tools):
MUST include exactly 5 specific AI tools from this list: {use_cases_str}
Use bullet points with hyphens (-), each AI tool on its own line.
Use this exact format:
"We've been working on AI tools for the {industry_label} sector:

- {ai_1}
- {ai_2}
- {ai_3}
- {ai_4}
- {ai_5}"

PARAGRAPH 3 — Case Study (1 sentence — specific outcome):
How other manufacturers are benefiting from AI.
NEVER mention {company_name} in this paragraph.
Use this exact format: "Many manufacturers are using this to increase production throughput and maintain 100% quality consistency."

PARAGRAPH 4 — CTA (1 sentence):
"Worth a quick 15-minute call this week?"

══════════════════════════════════════════
FORMATTING RULES:
══════════════════════════════════════════
- Each paragraph MUST be separated by \\n\\n (double newline)
- NO single-line emails — minimum 4 distinct paragraphs
- TARGET: 60-70 words total (excluding greeting and signature)
- MUST include 3-5 AI innovations in paragraph format (NO bullet points)
- Salutation: ALWAYS "Dear Mr. [Name],"

══════════════════════════════════════════
SUBJECT LINE RULES:
══════════════════════════════════════════
- Must be attractive and specific
- Use pattern: "[Benefit/Idea] at [Company]" or "[Company] — [Specific AI Idea]"
- Examples: "Cutting production delays at {company_name}", "{company_name} — AI for {ai_1}"
- NEVER use generic subjects like "Quick question"

══════════════════════════════════════════
BANNED (NEVER USE):
══════════════════════════════════════════
- "XYZ Inc.", "[Company Name]", "ABC Corp" — NEVER use placeholders
- "impressed by", "ever-evolving", "forward-thinking", "accelerate growth"
- "leveraging", "unlock", "streamline", "cutting-edge", "revolutionizing"
- "commitment to excellence", "business landscape", "data-driven decisions"
- NO software names: Google, Microsoft, SAP, Azure, IBM

Respond with ONLY valid JSON:
{{"subject": "[Attractive subject with company + benefit]", "body": "{salutation}\\n\\n[paragraph 1 - 1-2 lines]\\n\\n[paragraph 2 with 3-5 AI tools in prose]\\n\\n[paragraph 3]\\n\\n[paragraph 4]"}}"""

    from ai_handler import _call_groq, _parse_json_response

    response_text = _call_groq(groq_client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    # VALIDATION: Check paragraph structure and AI innovation inclusion
    if result and result.get("body"):
        body = result["body"]
        
        # Check paragraph count
        content_paragraphs = [p.strip() for p in body.split("\n\n") if p.strip() and "Dear" not in p and "Best Regards" not in p and "Solhod" not in p and "www.solhod" not in p]
        if len(content_paragraphs) < 4:
            logger.warning(f"Value email has only {len(content_paragraphs)} paragraphs (need 4), rebuilding for {company_name}")
            result["body"] = _build_short_email_value(company_name, contact_name, industry_label, services, products, pain_points, ai_innovations)
        
        # Check for AI innovations in email
        body_lower = body.lower()
        ai_innovation_count = sum(1 for innovation in ai_innovations if innovation.lower() in body_lower)
        if ai_innovation_count < 5:
            logger.warning(f"Value email has only {ai_innovation_count} AI innovations (need 5+), rebuilding for {company_name}")
            result["body"] = _build_short_email_value(company_name, contact_name, industry_label, services, products, pain_points, ai_innovations)

    if not result or "subject" not in result or "body" not in result:
        # Short fallback email — 4 paragraphs, no fluff, uses services/products
        result = {
            "subject": f"Quick question — {company_name}",
            "body": _build_short_email_value(company_name, contact_name, industry_label, services, products, pain_points, ai_innovations)
        }

    # Add signature
    body = result["body"]

    # Remove ANY AI-generated signature
    for sig in ["\n\nBest Regards", "\n\nBest", "\n\nRegards", "\n\nSincerely"]:
        if sig in body:
            body = body[:body.find(sig)]
            break

    # Remove "We at [Your Company]" placeholders
    body = re.sub(r"We at \[Your [^\]]+\] ", "", body, flags=re.IGNORECASE)

    # Aggressive AI fluff detection and rebuild
    ai_patterns = [
        "impressed by", "ever-evolving", "forward-thinking", "revolutionizing",
        "leveraging", "unlock", "accelerate", "well-positioned", "transformative",
        "commitment to excellence", "business landscape", "data-driven decisions",
        "exciting opportunities", "possibilities are significant", "scale efficiently",
        "i've been following", "impressive work", "smarter decision-making",
        "ai automation platform", "intelligent workflows", "streamline",
        "testament to", "built on a foundation", "navigate the", "landscape of",
        "embracing ai", "adopting intelligent", "enhance decision-making",
        "freeing up time", "driving growth", "ahead of the curve",
        "quality products", "strong presence", "strong market expertise",
        "delivering quality", "proven track record", "established name",
    ]

    body_lower = body.lower()
    word_count = len(body.split())

    # Rebuild if outside 60-70 word range OR has AI fluff
    if word_count < 60 or word_count > 70 or any(pat.lower() in body_lower for pat in ai_patterns):
        logger.info(f"Value email outside 60-70 word range ({word_count} words) or has fluff, rebuilding for {company_name}")
        body = _build_short_email_value(company_name, contact_name, industry_label, services, products, pain_points, ai_innovations)

    # ALWAYS use hardcoded Solhod signature
    body += (
        "\n\nBest Regards,\n"
        "Solhod Team\n"
        "www.solhod.com"
    )

    result["body"] = body
    result["subject"] = result.get("subject", f"AI growth opportunity — {company_name}")[:60]
    return result


def _build_short_email_value(company_name: str, contact_name: str, industry: str, services: str = "", products: str = "", pain_points: list = None, ai_innovations: list = None) -> str:
    """Build a guaranteed short, industry-specific email for value-driven approach — 4 paragraphs, 5-7 AI innovations as bullets."""
    salutation = get_salutation(contact_name)

    services_info = services or f"quality services in the {industry} sector"
    products_info = products or "strong product offerings"

    # Use industry pain points
    pp = pain_points or get_industry_pain_points(industry)
    pain_point_1 = pp[0] if pp else "process inefficiencies"

    # Use AI innovations (MANDATORY - include 5-7)
    if ai_innovations is None or len(ai_innovations) == 0:
        ai_innovations = get_ai_innovations_for_industry(industry, count=7)
    
    ai_1 = ai_innovations[0] if len(ai_innovations) > 0 else "automated workflow systems"
    ai_2 = ai_innovations[1] if len(ai_innovations) > 1 else "smart data analytics"
    ai_3 = ai_innovations[2] if len(ai_innovations) > 2 else "predictive analytics"
    ai_4 = ai_innovations[3] if len(ai_innovations) > 3 else "quality control automation"
    ai_5 = ai_innovations[4] if len(ai_innovations) > 4 else "inventory optimization"

    # PARAGRAPH 1: Company Introduction (2-2.5 lines — include research details)
    first_para = f"I came across {company_name} and was impressed by your work in the {industry} sector. Your expertise in {services[:100] if services else products[:100] or 'quality manufacturing solutions'} shows real dedication to quality."
    
    # PARAGRAPH 2: AI Innovations (bullet points - 5 top AI tools for their industry)
    second_para = f"We've been working on AI tools for the {industry} sector:\n\n- {ai_1}\n- {ai_2}\n- {ai_3}\n- {ai_4}\n- {ai_5}"
    
    # PARAGRAPH 3: Case Study (use specific outcome language)
    third_para = f"Many manufacturers are using this to increase production throughput and maintain 100% quality consistency."
    
    # PARAGRAPH 4: CTA
    cta = f"Worth a quick 15-minute call this week?"

    return (
        f"{salutation}\n\n"
        f"{first_para}\n\n"
        f"{second_para}\n\n"
        f"{third_para}\n\n"
        f"{cta}"
    )
