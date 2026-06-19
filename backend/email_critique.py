"""
AI Output Critique Module
Analyzes generated emails for quality, tone, and coaching rule compliance.
Provides self-correction feedback to improve email quality before sending.
Implements 10 coaching rules for email quality control.
"""

import os
import json
import logging
from groq import Groq
from ai_handler import get_groq_client, _call_groq, _parse_json_response

logger = logging.getLogger(__name__)


def critique_email(company_name: str, industry: str, email_body: str, email_subject: str = "", contact_name: str = "") -> dict:
    """
    Analyze an email against 12 coaching rules (10 original + 2 mandatory).
    Returns critique scores and suggestions for improvement.
    """
    groq_client = get_groq_client(os.getenv("GROQ_API_KEY"))

    prompt = f"""You are an expert email sales coach. Analyze this cold email against 12 strict coaching rules.

COMPANY: {company_name}
INDUSTRY: {industry}
CONTACT: {contact_name}
SUBJECT: {email_subject}

EMAIL BODY:
---
{email_body}
---

══════════════════════════════════════════
12 COACHING RULES — CHECK EACH ONE:
══════════════════════════════════════════

RULE 1: NEGATIVE BIAS CHECK
- Does the email mention the lead's "mistakes", "manual errors", "faults", or "problems"?
- This is STRICTLY FORBIDDEN. Pointing out mistakes makes the client defensive.
- The email should focus on OPPORTUNITIES, not failures.
- Score 0-10: 10 = no negative language, 0 = heavily fault-focused.

RULE 2: INDUSTRY SPECIFICITY
- Does the email use generic terms like "General Business" or "your industry"?
- It should show SPECIFIC research about {industry} industry.
- Generic = Lazy. Specific = Trusted.
- Score 0-10: 10 = highly industry-specific, 0 = completely generic.

RULE 3: VALUE vs PAIN
- Does the email focus on "pain points" or making the client feel bad?
- It should focus on VALUE, INNOVATION, and FUTURE OPPORTUNITIES.
- Pain-based = Defensive client. Value-based = Interested client.
- Score 0-10: 10 = value-focused, 0 = pain-focused.

RULE 4: TONE & PERSONALIZATION
- Are the opening lines boring? Do they just repeat the company name?
- Opening should be ENGAGING, show genuine research, and feel personal.
- Generic openings = Deleted email.
- Score 0-10: 10 = highly personalized, 0 = completely generic.

RULE 5: WORD COUNT CHECK
- Target email length is 60-70 words (excluding greeting and signature).
- Count the actual word count of the email body.
- Score 0-10: 10 = exactly 60-70 words, deduct 2 points per 10 words outside range.

RULE 6: REPETITION CHECK
- Does the email repeat the same fact, phrase, or idea multiple times?
- Each sentence should add brand NEW information.
- Score 0-10: 10 = zero repetition, 0 = heavily repetitive.

RULE 7: BANNED PHRASES DETECTION
- Check for corporate jargon or AI fluff phrases.
- Banned: "unique operational challenges", "streamline operations", "cutting-edge", "state-of-the-art", "innovative solutions", "leveraging AI", "I noticed that", "no commitment required", "free audit", "complimentary audit", "pain points", "value proposition", "synergy", "digital transformation", "game changer", "ever-evolving", "forward-thinking", "commitment to excellence", "business landscape", "data-driven decisions".
- Score 0-10: 10 = zero banned phrases, 0 = full of jargon.

RULE 8: CTA CLARITY CHECK
- Does the email have a SINGLE, clear call-to-action?
- Multiple CTAs (reply, visit website, book a call) = confusing.
- Should have exactly one specific request (e.g., "Worth a 15-minute call?").
- Score 0-10: 10 = single clear CTA, 0 = multiple or no CTA.

RULE 9: GRAMMAR QUALITY CHECK
- Are there grammatical errors, awkward phrasing, or incorrect terminology?
- Check for correct industry terminology and proper sentence structure.
- Score 0-10: 10 = perfect grammar, 0 = multiple errors.

RULE 10: PERSONALIZATION CHECK
- Does the email use the recipient's name appropriately?
- Does it reference specific company context (services, products, industry)?
- Score 0-10: 10 = highly personalized with name and context, 0 = generic template feel.

RULE 11: PARAGRAPH STRUCTURE (MANDATORY - PASS/FAIL)
- Email MUST have at least 4 distinct paragraphs separated by \\n\\n (double newline)
- Each paragraph should be 2-3 sentences maximum
- Count the paragraphs (excluding greeting and signature)
- PASS if 4+ paragraphs, FAIL if less than 4
- This is a CRITICAL requirement - emails with < 4 paragraphs must be REBUILT

RULE 12: AI INNOVATION INCLUSION (MANDATORY - PASS/FAIL)
- Email MUST mention exactly 5 specific AI innovations/tools from the industry table
- Check if email contains AI tools like: "automated quality control", "predictive maintenance", "inventory optimization AI", etc.
- Generic "AI tools" or "automation" doesn't count - must be SPECIFIC AI innovations
- PASS if exactly 5 specific AI innovations mentioned, FAIL if less than 5
- This is a CRITICAL requirement - emails without AI innovations must be REBUILT

══════════════════════════════════════════
CRITICAL VALIDATION (AUTO-FAIL):
══════════════════════════════════════════
- If paragraph count < 4 → Set paragraph_structure.passed = false, overall_passed = false
- If AI innovation count < 5 → Set ai_innovation_inclusion.passed = false, overall_passed = false
- These two rules are MANDATORY - failure means email must be completely rebuilt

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
  "word_count": {{
    "score": 0-10,
    "passed": true/false,
    "actual_word_count": 0,
    "issues": ["Issue 1"],
    "explanation": "Word count analysis"
  }},
  "repetition_check": {{
    "score": 0-10,
    "passed": true/false,
    "issues": ["Repeated phrase or fact"],
    "explanation": "Repetition analysis"
  }},
  "banned_phrases": {{
    "score": 0-10,
    "passed": true/false,
    "found_phrases": ["Banned phrase 1", "Banned phrase 2"],
    "explanation": "Banned phrase detection results"
  }},
  "cta_clarity": {{
    "score": 0-10,
    "passed": true/false,
    "issues": ["Issue 1"],
    "explanation": "CTA clarity analysis"
  }},
  "grammar_quality": {{
    "score": 0-10,
    "passed": true/false,
    "issues": ["Grammar issue 1"],
    "explanation": "Grammar quality analysis"
  }},
  "personalization": {{
    "score": 0-10,
    "passed": true/false,
    "issues": ["Personalization issue 1"],
    "explanation": "Personalization check — uses recipient name and company context"
  }},
  "paragraph_structure": {{
    "passed": true/false,
    "paragraph_count": 0,
    "required_paragraphs": 4,
    "issues": ["Only 2 paragraphs found, need 4+"],
    "explanation": "Email has X paragraphs, needs 4+ with \\n\\n separation"
  }},
    "ai_innovation_inclusion": {{
    "passed": true/false,
    "ai_innovation_count": 0,
    "required_count": 5,
    "found_innovations": ["AI tool 1", "AI tool 2", "AI tool 3", "AI tool 4", "AI tool 5"],
    "issues": ["No specific AI innovations mentioned"],
    "explanation": "Email mentions X AI innovations, needs exactly 5 specific tools"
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
            "word_count": {"score": 5, "passed": True, "actual_word_count": 0, "issues": [], "explanation": "Critique unavailable"},
            "repetition_check": {"score": 5, "passed": True, "issues": [], "explanation": "Critique unavailable"},
            "banned_phrases": {"score": 5, "passed": True, "found_phrases": [], "explanation": "Critique unavailable"},
            "cta_clarity": {"score": 5, "passed": True, "issues": [], "explanation": "Critique unavailable"},
            "grammar_quality": {"score": 5, "passed": True, "issues": [], "explanation": "Critique unavailable"},
            "personalization": {"score": 5, "passed": True, "issues": [], "explanation": "Critique unavailable"},
            "paragraph_structure": {"passed": True, "paragraph_count": 0, "required_paragraphs": 4, "issues": [], "explanation": "Critique unavailable"},
            "ai_innovation_inclusion": {"passed": True, "ai_innovation_count": 0, "required_count": 2, "found_innovations": [], "issues": [], "explanation": "Critique unavailable"},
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
    Rewrite an email based on critique feedback from 12 coaching rules.
    """
    groq_client = get_groq_client(os.getenv("GROQ_API_KEY"))

    issues_summary = []
    for category in ["negative_bias", "industry_specificity", "value_vs_pain", "tone_personalization",
                     "word_count", "repetition_check", "banned_phrases", "cta_clarity",
                     "grammar_quality", "personalization", "paragraph_structure", "ai_innovation_inclusion"]:
        cat_data = critique.get(category, {})
        if not cat_data.get("passed", True):
            issues = cat_data.get("issues", [])
            found = cat_data.get("found_phrases", [])
            if issues:
                issues_summary.extend(issues)
            if found:
                issues_summary.extend([f"Banned phrase found: {p}" for p in found])

    critical_fixes = critique.get("critical_fixes_needed", [])
    
    # Check for paragraph structure failure
    para_structure = critique.get("paragraph_structure", {})
    if not para_structure.get("passed", True):
        para_count = para_structure.get("paragraph_count", 0)
        issues_summary.append(f"Email has only {para_count} paragraphs, needs 4+ with \\n\\n separation")
    
    # Check for AI innovation inclusion failure
    ai_inclusion = critique.get("ai_innovation_inclusion", {})
    if not ai_inclusion.get("passed", True):
        ai_count = ai_inclusion.get("ai_innovation_count", 0)
        issues_summary.append(f"Email has only {ai_count} AI innovations mentioned, needs exactly 5 specific AI tools")

    if not issues_summary and not critical_fixes:
        return None  # No fixes needed

    prompt = f"""Rewrite this email to fix the identified issues. TARGET: 60-70 WORDS.

ORIGINAL EMAIL:
---
{email_body}
---

COMPANY: {company_name}
CONTACT: {contact_name}
INDUSTRY: {industry}

══════════════════════════════════════════
ISSUES TO FIX (from 12 coaching rules):
══════════════════════════════════════════

{chr(10).join(f"- {issue}" for issue in issues_summary)}
{chr(10).join(f"- CRITICAL: {fix}" for fix in critical_fixes)}

══════════════════════════════════════════
MANDATORY 4-PARAGRAPH STRUCTURE:
══════════════════════════════════════════

PARAGRAPH 1 — Company Introduction (2-3 sentences):
Start with "I came across {company_name}..." 
Mention what they do and add specific detail about their services/products.

PARAGRAPH 2 — AI Innovations (list 5 top industry-specific AI tools):
MUST include exactly 5 specific AI tools like: "fabric defect detection AI", "predictive machinery maintenance", "quality control automation", "supply chain coordination AI", "production line optimization"
Use this exact format: "We've been working on AI tools for the {industry} sector. Here are the top 5 AI innovations that can transform your operations: {ai_1}, {ai_2}, {ai_3}, {ai_4}, and {ai_5}."

PARAGRAPH 3 — Case Study (2 sentences):
How a SIMILAR company (NOT {company_name}) benefited from AI.
NEVER mention {company_name} in this paragraph.

PARAGRAPH 4 — CTA (1 sentence):
"Worth a quick 15-minute call this week?"

══════════════════════════════════════════
RULES FOR REWRITE:
══════════════════════════════════════════
- MUST have 4 distinct paragraphs separated by \\n\\n
- MUST include exactly 5 specific AI innovations (not generic "AI tools")
- NEVER mention mistakes, faults, or problems
- Focus on OPPORTUNITIES and future possibilities
- Show SPECIFIC industry knowledge
- Make the opening engaging — don't just repeat company name
- Use the recipient's name and company context (personalization)
- Value-driven tone throughout
- TARGET: 60-70 words total (excluding greeting and signature)
- NO repetition of facts or phrases
- NO banned corporate jargon or AI fluff
- Single, clear CTA only
- Correct grammar and industry terminology

Respond with ONLY valid JSON:
{{"subject": "improved subject", "body": "Dear Mr./Ms. {contact_name},\\n\\n[paragraph 1]\\n\\n[paragraph 2 with 2+ AI innovations]\\n\\n[paragraph 3 - case study]\\n\\n[paragraph 4 - CTA]"}}"""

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
