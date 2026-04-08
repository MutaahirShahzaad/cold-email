"""
Value-Driven AI Outreach Research Module
Focuses on opportunities, innovations, and future-ready strategies.
NEVER points out mistakes or faults.
"""

import os
import logging
from research import research_company
from ai_handler import get_groq_client

logger = logging.getLogger(__name__)


def value_driven_research(company_name: str, industry: str = "", sender_name: str = "", sender_company: str = "SolHud") -> dict:
    """
    Perform value-driven research for personalized positive outreach.
    Returns structured data for email generation.
    """
    groq_client = get_groq_client(os.getenv("GROQ_API_KEY"))

    # Step 1: Research the company
    raw_research = research_company(company_name)

    # Step 2: AI-powered value-driven analysis
    prompt = f"""You are an AI innovation strategist. Analyze this company and provide value-driven insights for a positive outreach email.

COMPANY: {company_name}
INDUSTRY: {industry}

RESEARCH DATA:
{raw_research}

RULES:
- NEVER point out mistakes, faults, or "problems"
- Focus on OPPORTUNITIES and FUTURE possibilities
- Be specific about AI innovations in this industry
- Tone: Professional, optimistic, forward-thinking

Respond ONLY with valid JSON — no preamble:
{{
  "ai_innovations": ["Specific AI innovation 1 in this industry", "Specific AI innovation 2"],
  "ai_tools": [
    {{"name": "Specific AI tool name", "what_it_does": "What this tool actually does", "benefit_for_company": "How it helps this specific company"}}
  ],
  "company_strengths": ["Strength 1 from research", "Strength 2 from research"],
  "personalized_angle": "One sentence about why this company is well-positioned for AI adoption"
}}"""

    from ai_handler import _call_groq, _parse_json_response

    response_text = _call_groq(groq_client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result:
        logger.warning(f"Value research failed for {company_name}, using fallback")
        result = {
            "ai_innovations": ["AI-powered demand forecasting", "Automated quality inspection systems"],
            "ai_tools": [
                {"name": "AI Demand Forecasting", "what_it_does": "Predicts customer demand using machine learning", "benefit_for_company": "Reduces waste and optimizes inventory"},
                {"name": "Computer Vision QC", "what_it_does": "Automatically detects defects in production", "benefit_for_company": "Improves quality and reduces returns"}
            ],
            "company_strengths": ["Established business presence"],
            "personalized_angle": f"{company_name} is well-positioned to leverage AI for continued growth."
        }

    return result


def generate_value_driven_email(company_name: str, contact_name: str, industry: str = "",
                                 sender_name: str = "", sender_company: str = "SolHud",
                                 sender_phone: str = "", sender_linkedin: str = "") -> dict:
    """
    Generate a positive, value-driven outreach email with proper paragraph formatting.
    """
    groq_client = get_groq_client(os.getenv("GROQ_API_KEY"))
    research_data = value_driven_research(company_name, industry, sender_name, sender_company)

    ai_innovations = research_data.get("ai_innovations", [])
    ai_tools = research_data.get("ai_tools", [])
    strengths = research_data.get("company_strengths", [])
    angle = research_data.get("personalized_angle", "")

    innovations_str = "\n".join([f"- {inv}" for inv in ai_innovations]) if ai_innovations else "AI-driven automation and smart analytics"
    tools_str = "\n".join([f"- {t['name']}: {t['what_it_does']} → {t['benefit_for_company']}" for t in ai_tools])
    strengths_str = ", ".join(strengths) if strengths else "strong market presence"

    prompt = f"""Write a professional B2B email for {company_name} about AI innovations.

══════════════════════════════════════════
EMAIL FORMAT — EXACT PARAGRAPH STRUCTURE:
══════════════════════════════════════════

Line 1: Dear Mr. {contact_name},
Line 2: (blank line)
Line 3-4: Short appreciation paragraph about {company_name}
Line 5: (blank line)
Line 6-8: Paragraph about AI INNOVATIONS in their industry. Name specific AI technologies and WHAT they actually DO:
{innovations_str}
Line 9: (blank line)
Line 10-12: Paragraph about specific AI TOOLS to implement:
{tools_str}
Line 13: (blank line)
Line 14-15: Future positioning paragraph: {angle}
Line 16: (blank line)
Line 17: Worth a quick 15-minute call to discuss the opportunities?

══════════════════════════════════════════
CRITICAL FORMATTING RULES:
══════════════════════════════════════════
- Each paragraph MUST be separated by EXACTLY ONE blank line
- Use \n\n between paragraphs (double newline)
- Each paragraph = 2-3 short sentences MAX
- NO wall of text. Clear paragraph breaks.
- Focus on AI INNOVATIONS — name specific AI tools and what they DO
- Be technical enough to show expertise, simple enough to be readable
- NEVER mention problems, faults, or mistakes
- 150-200 words total

Respond with ONLY valid JSON — no preamble:
{{"subject": "subject under 10 words", "body": "Dear Mr. {contact_name},\n\n[short paragraph]\n\n[AI innovations paragraph]\n\n[AI tools paragraph]\n\n[future paragraph]\n\nWorth a quick 15-minute call to discuss the opportunities?"}}"""

    from ai_handler import _call_groq, _parse_json_response

    response_text = _call_groq(groq_client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result or "subject" not in result or "body" not in result:
        # Fallback email with proper formatting
        tools_preview = ai_tools[0].get("name", "AI automation") if ai_tools else "AI automation"
        tools_preview2 = ai_tools[1].get("name", "predictive analytics") if len(ai_tools) > 1 else "predictive analytics"

        result = {
            "subject": f"AI innovation for {company_name}",
            "body": (
                f"Dear Mr. {contact_name},\n\n"
                f"I've been following {company_name}'s work — {strengths_str}.\n\n"
                f"The {industry} sector is seeing remarkable AI innovation right now. {innovations_str[0] if ai_innovations else 'AI-powered automation'} is helping companies transform their operations.\n\n"
                f"Two tools that could benefit {company_name}: {tools_preview} and {tools_preview2}. These can optimize workflows and improve decision-making.\n\n"
                f"{angle}\n\n"
                f"Worth a quick 15-minute call to discuss the opportunities?"
            )
        }

    # Add signature
    body = result["body"]
    for sig in ["\n\nBest", "\n\nRegards", "\n\nSincerely"]:
        if sig in body:
            body = body[:body.find(sig)]
            break

    body += (
        "\n\nBest Regards,\n"
        f"{sender_name or sender_company} Team\n"
        "www.solhud.com"
    )

    result["body"] = body
    result["subject"] = result.get("subject", f"AI innovation for {company_name}")[:60]
    return result
