"""
AI Output Critique Module
Analyzes generated emails for quality, tone, and coaching rule compliance.
Provides self-correction feedback to improve email quality before sending.
"""

import os
import json
import logging
from groq import Groq
from ai_handler import get_groq_client, _call_groq, _parse_json_response

logger = logging.getLogger(__name__)


def critique_email(company_name: str, industry: str, email_body: str, email_subject: str = "") -> dict:
    """
    Analyze an email for technical and psychological mistakes.
    Returns critique scores and suggestions for improvement.
    """
    groq_client = get_groq_client(os.getenv("GROQ_API_KEY"))

    prompt = f"""You are an expert email sales coach. Analyze this cold email against strict coaching rules.

COMPANY: {company_name}
INDUSTRY: {industry}
SUBJECT: {email_subject}

EMAIL BODY:
---
{email_body}
---

══════════════════════════════════════════
COACHING RULES — CHECK EACH ONE:
══════════════════════════════════════════

RULE 1: NEGATIVE BIAS CHECK
- Does the email mention the lead's "mistakes", "manual errors", "faults", or "problems"?
- This is STRICTLY FORBIDDEN. Pointing out mistakes makes the client defensive.
- The email should focus on OPPORTUNITIES, not failures.

RULE 2: INDUSTRY SPECIFICITY
- Does the email use generic terms like "General Business" or "your industry"?
- It should show SPECIFIC research about {industry} industry.
- Generic = Lazy. Specific = Trusted.

RULE 3: VALUE vs PAIN
- Does the email focus on "pain points" or making the client feel bad?
- It should focus on VALUE, INNOVATION, and FUTURE OPPORTUNITIES.
- Pain-based = Defensive client. Value-based = Interested client.

RULE 4: TONE & PERSONALIZATION
- Are the opening lines boring? Do they just repeat the company name?
- Opening should be ENGAGING, show genuine research, and feel personal.
- Generic openings = Deleted email.

RULE 5: PARAGRAPH FORMATTING
- Is the email a single wall of text?
- It MUST have clear paragraph breaks (blank lines between sections).
- Each paragraph should be substantive — 2-4 sentences with real detail.
- Professional business email format with proper spacing.
- NOT too short/generic — should show research and expertise.

══════════════════════════════════════════
RESPOND WITH ONLY VALID JSON — NO PREAMBLE:
══════════════════════════════════════════

{{
  "negative_bias": {{
    "score": 0-10,
    "passed": true/false,
    "issues": ["Issue 1", "Issue 2"],
    "explanation": "Why it passed or failed"
  }},
  "industry_specificity": {{
    "score": 0-10,
    "passed": true/false,
    "issues": ["Issue 1"],
    "explanation": "Why it passed or failed"
  }},
  "value_vs_pain": {{
    "score": 0-10,
    "passed": true/false,
    "issues": ["Issue 1"],
    "explanation": "Why it passed or failed"
  }},
  "tone_personalization": {{
    "score": 0-10,
    "passed": true/false,
    "issues": ["Issue 1"],
    "explanation": "Why it passed or failed"
  }},
  "paragraph_formatting": {{
    "score": 0-10,
    "passed": true/false,
    "issues": ["Issue 1 - e.g. wall of text detected"],
    "explanation": "Why it passed or failed"
  }},
  "overall_score": 0-10,
  "overall_passed": true/false,
  "suggested_improvements": [
    "Improvement suggestion 1",
    "Improvement suggestion 2"
  ],
  "critical_fixes_needed": [
    "Critical issue that MUST be fixed before sending"
  ]
}}"""

    response_text = _call_groq(groq_client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result:
        logger.warning(f"Critique failed for {company_name}, returning default pass")
        return {
            "negative_bias": {"score": 5, "passed": True, "issues": [], "explanation": "Critique unavailable"},
            "industry_specificity": {"score": 5, "passed": True, "issues": [], "explanation": "Critique unavailable"},
            "value_vs_pain": {"score": 5, "passed": True, "issues": [], "explanation": "Critique unavailable"},
            "tone_personalization": {"score": 5, "passed": True, "issues": [], "explanation": "Critique unavailable"},
            "overall_score": 5,
            "overall_passed": True,
            "suggested_improvements": [],
            "critical_fixes_needed": []
        }

    return result


def fix_email_based_on_critique(company_name: str, contact_name: str, industry: str,
                                 email_body: str, critique: dict, sender_name: str = "",
                                 sender_company: str = "SolHud") -> dict:
    """
    Rewrite an email based on critique feedback.
    """
    groq_client = get_groq_client(os.getenv("GROQ_API_KEY"))

    issues_summary = []
    for category in ["negative_bias", "industry_specificity", "value_vs_pain", "tone_personalization", "paragraph_formatting"]:
        cat_data = critique.get(category, {})
        if not cat_data.get("passed", True):
            issues_summary.extend(cat_data.get("issues", []))

    critical_fixes = critique.get("critical_fixes_needed", [])

    if not issues_summary and not critical_fixes:
        return None  # No fixes needed

    prompt = f"""Rewrite this email to fix the identified issues.

ORIGINAL EMAIL:
---
{email_body}
---

COMPANY: {company_name}
CONTACT: Mr. {contact_name}
INDUSTRY: {industry}

══════════════════════════════════════════
ISSUES TO FIX:
══════════════════════════════════════════

{chr(10).join(f"- {issue}" for issue in issues_summary)}
{chr(10).join(f"- CRITICAL: {fix}" for fix in critical_fixes)}

══════════════════════════════════════════
RULES FOR REWRITE:
══════════════════════════════════════════
- NEVER mention mistakes, faults, or problems
- Focus on OPPORTUNITIES and future possibilities
- Show SPECIFIC industry knowledge
- Make the opening engaging — don't just repeat company name
- Value-driven tone throughout
- EACH paragraph separated by a blank line (\n\n)
- Max 2-3 short sentences per paragraph
- 150-200 words total
- End with clear CTA

Respond with ONLY valid JSON:
{{"subject": "improved subject", "body": "Dear Mr. {contact_name},\\n\\n[improved email body]"}}"""

    response_text = _call_groq(groq_client, prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    if not result or "body" not in result:
        return None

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
    return result
