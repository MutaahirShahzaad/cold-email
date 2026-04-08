"""
Value-Driven AI Outreach Research Module
Focuses on opportunities, innovations, and future-ready strategies.
NEVER points out mistakes or faults.
"""

import os
import logging
from groq import Groq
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

══════════════════════════════════════════
YOUR TASK — PROVIDE POSITIVE, VALUE-DRIVEN INSIGHTS ONLY:
══════════════════════════════════════════

RULES:
- NEVER point out mistakes, faults, or "problems"
- Focus on OPPORTUNITIES and FUTURE possibilities
- Be specific and actionable
- Tone: Professional, optimistic, forward-thinking

Respond ONLY with valid JSON — no preamble:
{{
  "industry_trends": ["Trend 1", "Trend 2", "Trend 3"],
  "ai_opportunities": ["Opportunity 1", "Opportunity 2", "Opportunity 3"],
  "recommended_tools": [
    {{"name": "Tool Name", "purpose": "What it does", "benefit": "How it helps this company"}}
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
            "industry_trends": ["AI automation is transforming operations", "Smart businesses adopting intelligent workflows"],
            "ai_opportunities": ["Streamline repetitive tasks", "Enhance decision-making with data insights"],
            "recommended_tools": [
                {"name": "AI Automation Platform", "purpose": "Automate routine workflows", "benefit": "Save time for strategic work"}
            ],
            "company_strengths": ["Established business presence"],
            "personalized_angle": f"{company_name} is well-positioned to leverage AI for continued growth."
        }

    return result


def generate_value_driven_email(company_name: str, contact_name: str, industry: str = "",
                                 sender_name: str = "", sender_company: str = "SolHud",
                                 sender_phone: str = "", sender_linkedin: str = "") -> dict:
    """
    Generate a positive, value-driven outreach email.
    """
    groq_client = get_groq_client(os.getenv("GROQ_API_KEY"))
    research_data = value_driven_research(company_name, industry, sender_name, sender_company)

    trends = ", ".join(research_data.get("industry_trends", []))
    opportunities = ", ".join(research_data.get("ai_opportunities", []))
    tools = research_data.get("recommended_tools", [])
    strengths = research_data.get("company_strengths", [])
    angle = research_data.get("personalized_angle", "")

    tools_str = "\n".join([f"- {t['name']}: {t['purpose']} → {t['benefit']}" for t in tools]) if tools else "AI automation tools"
    strengths_str = ", ".join(strengths) if strengths else "strong market presence"

    prompt = f"""Write a positive, value-driven B2B outreach email for {company_name}.

══════════════════════════════════════════
EMAIL STRUCTURE:
══════════════════════════════════════════

PARAGRAPH 1 - APPRECIATION (2 sentences):
- Start with genuine appreciation about {company_name}
- Mention their strengths: {strengths_str}

PARAGRAPH 2 - INDUSTRY INSIGHT (2-3 sentences):
- Share positive industry trends: {trends}
- Show how forward-thinking companies are embracing AI

PARAGRAPH 3 - OPPORTUNITY (2 sentences):
- Highlight AI opportunities: {opportunities}
- Recommend tools:
{tools_str}

PARAGRAPH 4 - PERSONALIZED ANGLE (1-2 sentences):
- Use this angle: {angle}
- Position {company_name} as future-ready

PARAGRAPH 5 - CTA (1 sentence):
- "Worth a quick 15-minute call to explore how AI can accelerate your growth?"

══════════════════════════════════════════
CRITICAL RULES:
══════════════════════════════════════════
- NEVER mention problems, faults, or mistakes
- ALWAYS positive and forward-looking
- Professional but warm tone
- 150-200 words total
- End with clear CTA

Respond with ONLY valid JSON:
{{"subject": "subject under 10 words", "body": "Dear Mr. {contact_name},\\n\\n[full email body]"}}"""

    from ai_handler import _call_groq, _parse_json_response

    response_text = _call_groq(groq_client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result or "subject" not in result or "body" not in result:
        result = {
            "subject": f"AI growth opportunity — {company_name}",
            "body": (
                f"Dear Mr. {contact_name},\n\n"
                f"I've been following {company_name}'s progress — impressive work in the {industry} space.\n\n"
                f"AI is creating exciting opportunities for companies like yours. From automation to smarter decision-making, the possibilities are significant.\n\n"
                f"I'd love to share how forward-thinking businesses are using AI tools to scale efficiently.\n\n"
                f"Worth a quick 15-minute call to explore how AI can accelerate your growth?"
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
    result["subject"] = result.get("subject", f"AI growth opportunity — {company_name}")[:60]
    return result
