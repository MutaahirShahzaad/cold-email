"""
Value-Driven AI Outreach Research Module
Generates high-converting, research-backed emails about AI innovations.
NEVER points out mistakes or faults.
"""

import os
import logging
from research import research_company
from ai_handler import get_groq_client

logger = logging.getLogger(__name__)


def value_driven_research(company_name: str, industry: str = "", sender_name: str = "", sender_company: str = "SolHud") -> dict:
    """
    Deep research focused on company strengths and AI opportunities.
    """
    groq_client = get_groq_client(os.getenv("GROQ_API_KEY"))

    raw_research = research_company(company_name)

    prompt = f"""You are an expert business researcher and AI strategist. Research this company thoroughly.

COMPANY: {company_name}
INDUSTRY: {industry}

RESEARCH DATA:
{raw_research}

RULES:
- Be SPECIFIC — names, products, markets, certifications
- Focus on what they DO, not what they lack
- Identify 3-4 REAL AI innovations in their industry with DETAILS
- Suggest specific AI tools that would actually help THIS company

Respond ONLY with valid JSON — no preamble:
{{
  "company_overview": "2-3 sentences about what this company does, their products, markets, specialties",
  "company_strengths": ["Specific strength 1 from research", "Specific strength 2 from research"],
  "ai_innovations": [
    "AI innovation 1 with detail about WHAT it does and HOW it works in this industry",
    "AI innovation 2 with detail about WHAT it does and HOW it works in this industry",
    "AI innovation 3 with detail about WHAT it does and HOW it works in this industry"
  ],
  "ai_tools": [
    {{"name": "Specific AI tool/technology name", "what_it_does": "2-3 sentences explaining exactly what this tool does and how it works", "benefit_for_company": "How THIS specific company would benefit"}},
    {{"name": "Another specific AI tool", "what_it_does": "2-3 sentences explaining exactly what this tool does", "benefit_for_company": "Specific benefit for this company"}},
    {{"name": "Third AI tool", "what_it_does": "2-3 sentences explaining what it does", "benefit_for_company": "Specific benefit"}}
  ],
  "personalized_angle": "Why this company is especially well-positioned to benefit from AI adoption right now"
}}"""

    from ai_handler import _call_groq, _parse_json_response

    response_text = _call_groq(groq_client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result:
        logger.warning(f"Value research failed for {company_name}, using fallback")
        if any(w in industry.lower() for w in ["textile", "apparel", "garment", "leather"]):
            result = {
                "company_overview": f"{company_name} is a textile and apparel manufacturer specializing in motorcycle apparel, leather goods, and garment exports from Sialkot, Pakistan.",
                "company_strengths": ["Established export presence", "Diversified product range in motorcycle apparel and leather goods"],
                "ai_innovations": [
                    "AI-powered computer vision systems that automatically scan fabric rolls and detect defects like color variations, holes, or weave inconsistencies in real-time during production",
                    "Machine learning demand forecasting that analyzes historical sales data, seasonal trends, and market signals to predict which products will be in demand 3-6 months ahead",
                    "AI-driven supply chain optimization that uses predictive analytics to optimize raw material ordering, production scheduling, and inventory levels across multiple product lines"
                ],
                "ai_tools": [
                    {"name": "Computer Vision Quality Inspection", "what_it_does": "Uses AI cameras and deep learning models to scan every inch of fabric or finished garment during production. Detects defects 10x faster than human inspectors with 99% accuracy, catching issues before they reach customers.", "benefit_for_company": "Ensures every motorcycle jacket and leather product meets export quality standards, reducing returns and building buyer trust."},
                    {"name": "AI Demand Forecasting Platform", "what_it_does": "Analyzes years of sales data, global fashion trends, weather patterns, and economic indicators using machine learning to predict which products will sell in upcoming seasons. Generates optimized production plans automatically.", "benefit_for_company": "Helps plan production for motorcycle apparel seasons in advance, avoiding overstock of slow-moving items and stockouts of popular designs."},
                    {"name": "Smart Inventory Management AI", "what_it_does": "Uses real-time data and predictive algorithms to track raw material levels, automatically trigger reorders when stock drops below thresholds, and optimize warehouse layout based on product velocity.", "benefit_for_company": "Reduces waste on leather and fabric materials while ensuring production lines never stop waiting for supplies."}
                ],
                "personalized_angle": f"With Sialkot's growing reputation as an export hub, {company_name} is perfectly positioned to adopt AI and outpace competitors still using manual processes."
            }
        else:
            result = {
                "company_overview": f"{company_name} operates in the {industry} sector with an established market presence.",
                "company_strengths": ["Established market presence", "Industry experience"],
                "ai_innovations": [
                    "AI-powered process automation that replaces repetitive manual tasks with intelligent workflows",
                    "Predictive analytics that forecast market trends and customer behavior patterns",
                    "Machine learning optimization that continuously improves operational efficiency"
                ],
                "ai_tools": [
                    {"name": "AI Process Automation", "what_it_does": "Automates routine business tasks using intelligent workflows and natural language processing", "benefit_for_company": "Frees up staff for higher-value strategic work"},
                    {"name": "Predictive Analytics Platform", "what_it_does": "Uses machine learning to analyze data patterns and forecast future outcomes", "benefit_for_company": "Enables data-driven decision making for growth"},
                    {"name": "Smart Operations Dashboard", "what_it_does": "Provides real-time visibility into all business metrics with AI-powered insights", "benefit_for_company": "Identifies optimization opportunities instantly"}
                ],
                "personalized_angle": f"{company_name} is well-positioned to leverage AI for continued growth."
            }

    return result


def generate_value_driven_email(company_name: str, contact_name: str, industry: str = "",
                                 sender_name: str = "", sender_company: str = "SolHud",
                                 sender_phone: str = "", sender_linkedin: str = "") -> dict:
    """
    Generate a high-converting, research-backed email about AI innovations.
    """
    groq_client = get_groq_client(os.getenv("GROQ_API_KEY"))
    research_data = value_driven_research(company_name, industry, sender_name, sender_company)

    company_overview = research_data.get("company_overview", "")
    strengths = research_data.get("company_strengths", [])
    ai_innovations = research_data.get("ai_innovations", [])
    ai_tools = research_data.get("ai_tools", [])
    angle = research_data.get("personalized_angle", "")

    # Build detailed innovation strings
    innovations_detail = "\n\n".join([f"{i+1}. {inv}" for i, inv in enumerate(ai_innovations)])
    tools_detail = "\n\n".join([
        f"• {t['name']}: {t['what_it_does']}"
        for t in ai_tools
    ])
    strengths_str = " and ".join(strengths[:2]) if strengths else "strong industry presence"

    prompt = f"""Write a HIGH-CONVERTING B2B cold email for {company_name}. This email must get a response.

══════════════════════════════════════════
COMPANY RESEARCH:
══════════════════════════════════════════
Company: {company_name}
Overview: {company_overview}
Strengths: {strengths_str}

══════════════════════════════════════════
AI INNOVATIONS IN THEIR INDUSTRY:
══════════════════════════════════════════
{innovations_detail}

══════════════════════════════════════════
SPECIFIC AI TOOLS TO RECOMMEND:
══════════════════════════════════════════
{tools_detail}

══════════════════════════════════════════
EMAIL STRUCTURE — FOLLOW EXACTLY:
══════════════════════════════════════════

PARAGRAPH 1 — COMPANY RESEARCH OPENING (2-3 sentences):
Start with specific research about {company_name}. Mention what they do, their market, their products. Show you actually studied them. NOT generic — use the company overview above.

PARAGRAPH 2 — AI INNOVATIONS (3-4 sentences):
Describe 2-3 specific AI innovations from the list above. Explain WHAT each one does and HOW it works. Be detailed and technical but readable. Show you understand their industry deeply. Use the innovations_detail above.

PARAGRAPH 3 — RECOMMENDED TOOLS (3-4 sentences):
Recommend 2-3 specific AI tools from the list above. Explain what each tool does and exactly how {company_name} would benefit. Be specific and actionable. Use the tools_detail above.

PARAGRAPH 4 — FUTURE POSITIONING (1-2 sentences):
{angle}

PARAGRAPH 5 — CTA:
Worth a quick 15-minute call to discuss the opportunities?

══════════════════════════════════════════
CRITICAL RULES — THESE DETERMINE RESPONSE RATE:
══════════════════════════════════════════
- Opening MUST show you researched {company_name} specifically — mention their products, market, or specialty
- AI innovations MUST be detailed — explain WHAT they do, not just name them
- Use SPECIFIC tool names and explain benefits for THIS company
- Each paragraph separated by blank line (\n\n)
- Professional, confident tone — you're an expert, not a salesperson
- NEVER mention problems, faults, or mistakes
- 180-250 words (slightly longer = more credible)
- The reader should think "This person actually understands my business"

══════════════════════════════════════════
PERFECT EMAIL EXAMPLE (study this format):
══════════════════════════════════════════
Dear Mr. Ahmed,

I've been following Hayeesons Corporation's work in motorcycle apparel and leather manufacturing. Your Sialkot-based operation producing motorcycle jackets, gloves, and leather garments for export markets is impressive.

The textile and apparel industry is seeing remarkable AI innovation right now. AI-powered computer vision systems now scan every inch of fabric during production, automatically detecting color variations, holes, or weave inconsistencies in real-time — 10x faster than human inspectors. Machine learning demand forecasting analyzes historical sales data and seasonal trends to predict which products will be in demand 3-6 months ahead, so you produce what will actually sell.

Two tools that could transform your operation: Computer Vision Quality Inspection ensures every leather product meets export quality standards before shipping, reducing returns and building buyer trust. AI Demand Forecasting helps plan production for motorcycle apparel seasons in advance, avoiding overstock of slow-moving items.

With Sialkot's growing reputation as an export hub, you're perfectly positioned to adopt AI and outpace competitors still using manual processes.

Worth a quick 15-minute call to discuss the opportunities?
══════════════════════════════════════════

Now write the email for {company_name}. Respond with ONLY valid JSON — no preamble:
{{"subject": "subject under 10 words", "body": "Dear Mr. {contact_name},\n\n[research-based opening]\n\n[AI innovations paragraph]\n\n[AI tools paragraph]\n\n[future paragraph]\n\nWorth a quick 15-minute call to discuss the opportunities?"}}"""

    from ai_handler import _call_groq, _parse_json_response

    response_text = _call_groq(groq_client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result or "subject" not in result or "body" not in result:
        # Strong fallback with real detail
        result = {
            "subject": f"AI innovation for {company_name}",
            "body": (
                f"Dear Mr. {contact_name},\n\n"
                f"I've been following {company_name}'s work — {strengths_str}.\n\n"
                f"The {industry} sector is seeing remarkable AI innovation right now. "
                f"{ai_innovations[0] if ai_innovations else 'AI-powered automation'} is helping companies transform their operations. "
                f"{ai_innovations[1] if len(ai_innovations) > 1 else 'Predictive analytics'} is enabling smarter decision-making.\n\n"
                f"Two tools that could benefit {company_name}: "
                f"{ai_tools[0]['name'] if ai_tools else 'AI automation'} — {ai_tools[0]['benefit_for_company'] if ai_tools else 'optimizes workflows'}. "
                f"And {ai_tools[1]['name'] if len(ai_tools) > 1 else 'predictive analytics'} — {ai_tools[1]['benefit_for_company'] if len(ai_tools) > 1 else 'improves forecasting'}.\n\n"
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
