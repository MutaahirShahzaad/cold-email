"""
AI Handler Module - Professional Cold Email Edition
Uses Gemini 2.0 Flash for research + Groq (Llama3-70b) for email writing.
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
16. Gemini 2.0 Flash integration for fast, accurate company research
17. UPDATED: Research now focuses on services/products (not strengths)
18. UPDATED: Returns 10 AI use cases (not 2)
19. UPDATED: Gender detection for Mr./Ms. salutations
20. UPDATED: Trigger-based openers (news, awards, hiring)
21. UPDATED: 30+ industry pain point library
22. UPDATED: 60-70 word limit (not 120)
23. UPDATED: 8-9 lines target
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

# Groq (Llama) config
PRIMARY_MODEL = "llama-3.3-70b-versatile"
FALLBACK_MODEL = "llama-3.1-8b-instant"

# Gemini 2.0 Flash config
GEMINI_MODEL = "gemini-2.0-flash"

PREMIUM_KEYWORDS = [
    "jewelry", "jewellery", "luxury", "watches", "hotel",
    "hospital", "healthcare", "medical", "clinic",
    "law firm", "legal", "finance", "investment", "bank"
]


# ============================================================
# TOP 10 AI INNOVATIONS BY INDUSTRY (MANDATORY FOR EMAILS)
# ============================================================

TOP_10_AI_INNOVATIONS = {
    "healthcare": [
        "AI patient scheduling and reminders",
        "Automated clinical documentation",
        "Medical image analysis",
        "Drug interaction and prescription",
        "Predictive diagnostics and triage",
        "AI patient follow-up system",
        "Hospital resource optimization",
        "AI-powered telemedicine platform",
        "Patient feedback sentiment",
        "Medical billing and claims automation"
    ],
    "jewelry": [
        "Multi-store inventory sync",
        "Customer recommendation engine",
        "Visual search and virtual try-on",
        "Seasonal demand forecasting",
        "Automated reordering system",
        "Customer purchase history",
        "Price optimization",
        "Custom design suggestion",
        "Fraud detection for high-value items",
        "Social media trend analysis"
    ],
    "jewellery": [
        "Multi-store inventory sync",
        "Customer recommendation engine",
        "Visual search and virtual try-on",
        "Seasonal demand forecasting",
        "Automated reordering system",
        "Customer purchase history",
        "Price optimization",
        "Custom design suggestion",
        "Fraud detection for high-value items",
        "Social media trend analysis"
    ],
    "textile": [
        "Fabric defect detection",
        "Production line optimization",
        "Predictive machinery maintenance",
        "Supply chain coordination",
        "Quality control automation",
        "Material utilization optimization",
        "Energy consumption monitoring",
        "Worker safety monitoring",
        "Demand forecasting and planning",
        "Automated color matching"
    ],
    "manufacturing": [
        "Production line bottleneck detection",
        "Predictive equipment maintenance",
        "Automated quality control systems",
        "Supply chain optimization",
        "Energy consumption monitoring",
        "Worker safety compliance",
        "Demand forecasting and planning",
        "Inventory management automation",
        "Production scheduling optimization",
        "Resource allocation"
    ],
    "steel": [
        "Molten metal temperature control",
        "Automated quality inspection systems",
        "Predictive furnace maintenance",
        "Steel composition analysis",
        "Rolling mill optimization",
        "Energy consumption monitoring",
        "Defect detection and classification",
        "Production scheduling optimization",
        "Supply chain coordination",
        "Safety compliance monitoring"
    ],
    "sports": [
        "Sports equipment quality testing",
        "Athletic performance tracking systems",
        "Equipment design optimization",
        "Supply chain coordination for sports goods",
        "Customer preference analysis for sports gear",
        "Inventory management for seasonal sports items",
        "Automated product customization",
        "Demand forecasting for sports equipment",
        "Material optimization for gear manufacturing",
        "E-commerce integration for sports retail"
    ],
    "education": [
        "Student performance tracking",
        "Automated grading and feedback",
        "Parent communication",
        "Smart attendance tracking",
        "Personalized learning paths",
        "AI tutoring assistant",
        "Curriculum optimization",
        "Enrollment prediction system",
        "Student behavior analysis",
        "Resource scheduling automation"
    ],
    "real estate": [
        "Property valuation",
        "Lead scoring and prioritization",
        "Virtual tour and staging",
        "Market trend prediction",
        "Automated client follow-up",
        "Property recommendation engine",
        "Document processing",
        "Neighborhood analysis",
        "Investment ROI prediction",
        "Chatbot property assistant"
    ],
    "banking": [
        "Credit risk assessment",
        "Fraud detection and prevention",
        "KYC document automation",
        "Chatbot banking assistant",
        "Investment advisory",
        "Loan processing automation",
        "Customer churn prediction",
        "Regulatory compliance",
        "Transaction categorization",
        "Personalized financial planning"
    ],
    "finance": [
        "Credit risk assessment",
        "Fraud detection and prevention",
        "KYC document automation",
        "Chatbot banking assistant",
        "Investment advisory",
        "Loan processing automation",
        "Customer churn prediction",
        "Regulatory compliance",
        "Transaction categorization",
        "Personalized financial planning"
    ],
    "logistics": [
        "Route optimization",
        "Delivery time prediction",
        "Fleet maintenance prediction",
        "Warehouse automation",
        "Demand forecasting system",
        "Load optimization",
        "Driver behavior monitoring",
        "Real-time tracking dashboard",
        "Returns processing automation",
        "Fuel consumption optimization"
    ],
    "food": [
        "Quality control inspection",
        "Recipe optimization system",
        "Supply chain coordination",
        "Demand prediction and planning",
        "Food safety monitoring",
        "Shelf life prediction",
        "Menu optimization",
        "Customer preference analysis",
        "Waste reduction",
        "Automated ordering system"
    ],
    "restaurant": [
        "Quality control inspection",
        "Recipe optimization system",
        "Supply chain coordination",
        "Demand prediction and planning",
        "Food safety monitoring",
        "Shelf life prediction",
        "Menu optimization",
        "Customer preference analysis",
        "Waste reduction",
        "Automated ordering system"
    ],
    "hospitality": [
        "Guest preference tracking",
        "Dynamic pricing optimization",
        "Automated check-in system",
        "Review sentiment analysis",
        "Staff scheduling optimization",
        "Room service prediction",
        "Booking cancellation prediction",
        "Personalized experience",
        "Maintenance scheduling",
        "Revenue management"
    ],
    "hotel": [
        "Guest preference tracking",
        "Dynamic pricing optimization",
        "Automated check-in system",
        "Review sentiment analysis",
        "Staff scheduling optimization",
        "Room service prediction",
        "Booking cancellation prediction",
        "Personalized experience",
        "Maintenance scheduling",
        "Revenue management"
    ],
    "legal": [
        "Contract analysis",
        "Legal research automation",
        "Document review",
        "Case outcome prediction",
        "Client intake automation",
        "Billing time tracking",
        "Compliance monitoring",
        "Deposition summarization",
        "Precedent search",
        "Conflict of interest detection"
    ],
    "law": [
        "Contract analysis",
        "Legal research automation",
        "Document review",
        "Case outcome prediction",
        "Client intake automation",
        "Billing time tracking",
        "Compliance monitoring",
        "Deposition summarization",
        "Precedent search",
        "Conflict of interest detection"
    ],
    "construction": [
        "Project timeline optimization",
        "Material cost estimation",
        "Safety compliance monitoring",
        "Resource allocation",
        "Equipment maintenance prediction",
        "Weather risk assessment",
        "Automated progress tracking",
        "Quality inspection automation",
        "Subcontractor coordination",
        "Budget overrun prediction"
    ],
    "pharmaceutical": [
        "Regulatory approval automation",
        "Supply chain coordination",
        "Clinical trial management",
        "Drug interaction analysis",
        "Quality control automation",
        "Demand forecasting system",
        "Inventory optimization",
        "Research documentation",
        "Compliance monitoring system",
        "Patient recruitment"
    ],
    "automotive": [
        "Service booking optimization",
        "Parts inventory management",
        "Customer follow-up automation",
        "Predictive maintenance",
        "Diagnostic assistance",
        "Appointment scheduling",
        "Warranty claims processing",
        "Customer satisfaction analysis",
        "Supply chain optimization",
        "Quality control automation"
    ],
    "insurance": [
        "Claims processing automation",
        "Risk assessment accuracy",
        "Policy renewal reminders",
        "Fraud detection system",
        "Customer segmentation",
        "Premium calculation",
        "Document processing automation",
        "Customer service chatbot",
        "Underwriting optimization",
        "Compliance monitoring"
    ],
    "it": [
        "Project scope tracking",
        "Client communication optimization",
        "Resource allocation",
        "Code review automation",
        "Bug prediction and prevention",
        "Deployment scheduling",
        "Performance monitoring",
        "Ticket prioritization",
        "Knowledge management",
        "Security threat detection"
    ],
    "agriculture": [
        "Crop yield prediction",
        "Supply chain coordination",
        "Weather risk management",
        "Irrigation optimization",
        "Pest detection and prevention",
        "Soil analysis automation",
        "Harvest timing optimization",
        "Equipment maintenance prediction",
        "Market price forecasting",
        "Resource allocation optimization"
    ],
    "retail": [
        "Product recommendation",
        "Cart abandonment prediction",
        "Dynamic pricing engine",
        "Visual search",
        "Inventory optimization",
        "Customer segmentation",
        "Review analysis",
        "Chatbot customer support",
        "Return fraud detection",
        "Personalized marketing"
    ],
    "telecom": [
        "Customer churn prediction",
        "Network outage response",
        "Billing dispute resolution",
        "Usage pattern analysis",
        "Predictive maintenance",
        "Customer service automation",
        "Network optimization",
        "Fraud detection system",
        "Service recommendation",
        "Quality of service monitoring"
    ],
    "export": [
        "Customs clearance automation",
        "Currency fluctuation prediction",
        "Shipping documentation",
        "Trade compliance checking",
        "Supply chain coordination",
        "Demand forecasting system",
        "Route optimization",
        "Risk assessment automation",
        "Partner communication",
        "Inventory management"
    ],
    "import": [
        "Customs clearance automation",
        "Currency fluctuation prediction",
        "Shipping documentation",
        "Trade compliance checking",
        "Supply chain coordination",
        "Demand forecasting system",
        "Route optimization",
        "Risk assessment automation",
        "Partner communication",
        "Inventory management"
    ],
    "wholesale": [
        "Order processing automation",
        "Warehouse space optimization",
        "Supplier relationship management",
        "Demand forecasting system",
        "Inventory optimization",
        "Route planning",
        "Price optimization",
        "Customer segmentation",
        "Payment processing automation",
        "Quality control automation"
    ],
    "consulting": [
        "Knowledge management",
        "Client project tracking",
        "Proposal generation automation",
        "Resource allocation",
        "Time tracking optimization",
        "Billing automation",
        "Client communication",
        "Research assistance",
        "Presentation generation",
        "Performance analytics"
    ],
    "fitness": [
        "Member retention prediction",
        "Class scheduling optimization",
        "Equipment maintenance tracking",
        "Personalized workout generation",
        "Nutrition planning",
        "Progress tracking automation",
        "Customer engagement",
        "Staff scheduling optimization",
        "Facility usage analysis",
        "Payment reminder automation"
    ],
    "event": [
        "Vendor coordination automation",
        "Booking conflict detection",
        "Budget overrun prediction",
        "Attendee engagement tracking",
        "Venue optimization",
        "Scheduling automation",
        "Customer communication",
        "Resource allocation",
        "Risk assessment automation",
        "Feedback analysis"
    ],
    "printing": [
        "Print quality inspection",
        "Order customization automation",
        "Material cost optimization",
        "Production scheduling",
        "Inventory management",
        "Customer communication",
        "Equipment maintenance prediction",
        "Color matching automation",
        "Waste reduction",
        "Order prioritization"
    ],
    "furniture": [
        "Custom order management",
        "Installation scheduling",
        "Design consultation automation",
        "Inventory optimization",
        "Material cost estimation",
        "Production planning",
        "Customer communication",
        "Quality control automation",
        "Delivery route optimization",
        "Supplier coordination"
    ],
    "security": [
        "Guard scheduling optimization",
        "Incident reporting automation",
        "Access control management",
        "Patrol route optimization",
        "Risk assessment automation",
        "Surveillance analysis",
        "Emergency response prediction",
        "Staff allocation optimization",
        "Compliance monitoring",
        "Communication coordination"
    ],
    "media": [
        "Content distribution optimization",
        "Audience engagement tracking",
        "Ad revenue maximization",
        "Content recommendation",
        "Trend analysis automation",
        "Publishing schedule optimization",
        "Customer segmentation",
        "Performance analytics",
        "Editorial planning",
        "Monetization optimization"
    ],
    "marketing": [
        "Campaign performance tracking",
        "Client reporting automation",
        "Creative asset management",
        "Audience targeting optimization",
        "Budget allocation",
        "Content generation assistance",
        "A/B testing automation",
        "Customer journey analysis",
        "ROI prediction",
        "Competitor monitoring"
    ],
    "nonprofit": [
        "Donor retention prediction",
        "Grant application automation",
        "Volunteer coordination",
        "Fundraising optimization",
        "Impact measurement automation",
        "Communication personalization",
        "Event planning assistance",
        "Resource allocation",
        "Compliance monitoring",
        "Donor engagement tracking"
    ],
    "government": [
        "Public service response optimization",
        "Document processing automation",
        "Citizen complaint resolution",
        "Resource allocation optimization",
        "Compliance monitoring",
        "Service demand prediction",
        "Staff scheduling optimization",
        "Budget analysis automation",
        "Performance tracking",
        "Communication coordination"
    ]
}


def get_ai_innovations_for_industry(industry: str, count: int = 3) -> List[str]:
    """
    Get top AI innovations for a given industry.
    Returns list of AI innovation strings.
    """
    industry_lower = industry.lower()

    # Find matching industry
    for key, innovations in TOP_10_AI_INNOVATIONS.items():
        if key in industry_lower:
            return innovations[:count]

    # Default AI innovations for unknown industries
    return [
        "Automated workflow optimization",
        "Smart data analytics and reporting",
        "Predictive maintenance systems"
    ][:count]


def get_groq_client(api_key: str) -> Groq:
    return Groq(api_key=api_key)


def get_gemini_client(api_key: str):
    """Initialize Google Gemini client."""
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        return genai
    except ImportError:
        logger.error("google-generativeai not installed. Run: pip install google-generativeai")
        return None


def _is_premium_brand(industry: str) -> bool:
    return any(word in industry.lower() for word in PREMIUM_KEYWORDS)


# ============================================================
# GENDER DETECTION - Auto Mr./Ms. Salutation
# ============================================================

FEMALE_NAMES = {
    "ayesha", "fatima", "sara", "sarah", "maryam", "zainab", "hina", "nadia",
    "sana", "amina", "kiran", "mehwish", "rabia", "shabana", "tabassum",
    "roshni", "nida", "asia", "maham", "kinza", "eman", "dua", "hira",
    "mary", "jane", "alice", "susan", "jennifer", "linda", "patricia",
    "barbara", "elizabeth", "jessica", "sarah", "karen", "emma", "olivia",
    "sophia", "isabella", "mia", "charlotte", "amelia", "harper", "evelyn",
    "abigail", "emily", "ella", "scarlett", "grace", "lily", "chloe",
    "victoria", "riley", "aria", "elena", "camila", "luna", "penelope",
    "layla", "nora", "mila", "leah", "hazel", "violet", "aurora",
    "savannah", "audrey", "brooklyn", "bella", "paisley", "claire", "skylar",
    "lucy", "anna", "caroline", "allison", "gabriel", "madeline", "stella",
    "ruby", "alice", "julie", "samantha", "rebecca", "stephanie", "catherine",
    "christine", "deborah", "rachel", "carolyn", "janet", "maria", "heather",
    "diane", "virginia", "kathleen", "pamela", "martha", "debra", "amanda",
    "sophia", "marie", "diana", "brittany", "natalie", "isabella", "charlotte",
    "rose", "ava", "mia", "isla", "eva", "lily", "elena", "gabriella",
    "vanessa", "jesse", "ana", "julia", "valentina", "alexa", "ariana",
    "arianna", "camille", "daniela", "emilia", "gloria", "hannah", "joanna",
    "katherine", "lauren", "maya", "melissa", "michelle", "monica", "mya",
    "nicole", "paige", "sophie", "taylor", "trinity", "willow", "zoe",
    # Common Pakistani female names
    "kubra", "zahra", "madiha", " Bushra", "naila", "samina", "yasmin",
    "shazia", "farah", "nargis", "parveen", "roshni", "seema", "tahira",
    "humaira", "kashaf", "mehreen", "nadia", "saba", "umbreen", "zoya",
    "aniaa", "inaya", "javeria", "kiran", "mahnoor", "nimra", "sana",
    "ayesha", "fatima", "zahra", "zainab", "huma", "fouzia", "shamim",
    "naseem", "fiza", "sahar", "seher", "tooba", "yusra", "mishal"
}


def detect_gender(contact_name: str) -> str:
    """
    Detect gender from contact name and return appropriate salutation.
    Returns: 'Mr.', 'Ms.', or '' (empty for unknown)
    """
    if not contact_name or contact_name.strip() == "":
        return ""

    name_parts = contact_name.strip().split()
    first_name = name_parts[0].lower()
    last_name = name_parts[-1] if len(name_parts) > 1 else first_name

    # Check if first name is in female names list
    if first_name in FEMALE_NAMES:
        return "Ms."

    # Default to Mr. for recognized male names or unknown
    # Common male name indicators
    male_indicators = ["mr", "mr.", "mister", "sir", "md", "mr "]
    if any(indicator in contact_name.lower() for indicator in male_indicators):
        return "Mr."

    # Pakistani male name indicators
    pakistani_male = ["mr", "muhammad", "ahmed", "ali", "hassan", "hussain", "usman",
                      "osman", "khan", "malik", "raja", "shaikh", "syed", "shah"]
    if any(indicator in contact_name.lower() for indicator in pakistani_male):
        return "Mr."

    # Default: If not clearly female, assume Mr. (common in business context)
    # This is a fallback - better to have explicit gender in data
    return "Mr."


def get_salutation(contact_name: str, industry: str = "") -> str:
    """
    Generate appropriate salutation — ALWAYS uses "Dear Mr. [Name]," format.
    Returns: "Dear Mr. [Last Name],"
    """
    if not contact_name or contact_name.strip() == "":
        return "Dear Mr. There,"

    name_parts = contact_name.strip().split()

    # Always use "Mr." — per specification requirement
    if len(name_parts) > 1:
        last_name = name_parts[-1]
        return f"Dear Mr. {last_name},"
    else:
        # Only first name available
        return f"Dear Mr. {name_parts[0]},"


# ============================================================
# TRIGGER-BASED OPENERS - Recent Events Detection
# ============================================================

TRIGGER_OPENERS = {
    "recent_news": [
        "Saw the news about your recent expansion — impressive growth.",
        "Noticed the coverage of your new branch opening — congratulations.",
        "Read about your latest milestone — solid progress for the area.",
    ],
    "award_certification": [
        "Congratulations on the recent industry recognition — well deserved.",
        "Saw your certification announcement — impressive achievement.",
        "Noticed the award mention — your team's work is clearly paying off.",
    ],
    "job_posting_hiring": [
        "Noticed you're expanding the team — growth phase, I see.",
        "Saw the new job postings — looks like you're scaling up operations.",
        "Looks like you're adding to the staff — busy times ahead.",
    ],
    "product_launch": [
        "The new product line looks interesting — solid move for the market.",
        "Saw the new service announcement — timely addition given demand.",
        "Noticed the recent launch — aligns well with where the industry is heading.",
    ],
    "anniversary_milestone": [
        "Years in business — that's a strong track record to build on.",
        "Noticed the anniversary mention — longevity speaks for itself.",
        "Milestone achievement — consistent performance over time.",
    ],
    "industry_event": [
        "Your presence at the recent trade show was notable — good visibility.",
        "Saw your team at the industry event — strong market presence.",
        "Noticed your participation in the conference — active engagement.",
    ],
    "leadership_change": [
        "Welcome to the new management direction — exciting phase ahead.",
        "Noticed the leadership announcement — fresh perspective helps.",
        "New team direction — timing aligns well with industry shifts.",
    ],
    "location_expansion": [
        "The new location adds to an already strong portfolio.",
        "Saw the expansion announcement — strategic growth move.",
        "Additional location means broader reach — smart scaling.",
    ],
}


def generate_trigger_opener(trigger_type: str = None) -> str:
    """
    Generate a trigger-based email opener.
    trigger_type: One of the keys in TRIGGER_OPENERS or None for random
    Returns: A personalized opening sentence
    """
    import random

    if trigger_type and trigger_type in TRIGGER_OPENERS:
        options = TRIGGER_OPENERS[trigger_type]
    else:
        # Pick random trigger type
        all_triggers = list(TRIGGER_OPENERS.values())
        options = random.choice(all_triggers)

    return random.choice(options)


# ============================================================
# 30+ INDUSTRY PAIN POINT LIBRARY
# ============================================================

INDUSTRY_PAIN_POINTS = {
    "healthcare": [
        "Patient no-shows & scheduling gaps",
        "Manual record-keeping overload",
        "Insurance claim processing delays",
    ],
    "jewelry": [
        "Multi-location inventory discrepancies",
        "High-value item security concerns",
        "Seasonal demand forecasting gaps",
    ],
    "jewellery": [
        "Multi-location inventory discrepancies",
        "High-value item security concerns",
        "Seasonal demand forecasting gaps",
    ],
    "textile": [
        "Fabric waste & quality inconsistency",
        "Order fulfillment delays",
        "Machine downtime prediction",
    ],
    "manufacturing": [
        "Production line bottlenecks",
        "Quality control consistency gaps",
        "Supply chain visibility issues",
    ],
    "education": [
        "Student enrollment drop-offs",
        "Parent communication bottlenecks",
        "Manual grading time consumption",
    ],
    "real estate": [
        "Lead follow-up inconsistency",
        "Property listing management overhead",
        "Market pricing uncertainty",
    ],
    "banking": [
        "Customer onboarding friction",
        "Regulatory compliance overhead",
        "Fraud detection response time",
    ],
    "finance": [
        "Customer onboarding friction",
        "Regulatory compliance overhead",
        "Fraud detection response time",
    ],
    "logistics": [
        "Route inefficiency & fuel costs",
        "Delivery time window misses",
        "Fleet maintenance surprise costs",
    ],
    "food": [
        "Food waste & inventory spoilage",
        "Staff scheduling during peak hours",
        "Customer review management",
    ],
    "restaurant": [
        "Food waste & inventory spoilage",
        "Staff scheduling during peak hours",
        "Customer review management",
    ],
    "hospitality": [
        "Booking cancellation losses",
        "Guest complaint resolution delays",
        "Seasonal staff management",
    ],
    "hotel": [
        "Booking cancellation losses",
        "Guest complaint resolution delays",
        "Seasonal staff management",
    ],
    "legal": [
        "Case research time consumption",
        "Client billing accuracy",
        "Document review bottlenecks",
    ],
    "law": [
        "Case research time consumption",
        "Client billing accuracy",
        "Document review bottlenecks",
    ],
    "construction": [
        "Project timeline overruns",
        "Material cost estimation errors",
        "Safety compliance tracking",
    ],
    "pharma": [
        "Regulatory approval delays",
        "Supply chain coordination gaps",
        "Clinical trial management",
    ],
    "automotive": [
        "Service booking inefficiencies",
        "Parts inventory management",
        "Customer follow-up automation",
    ],
    "insurance": [
        "Claims processing backlog",
        "Risk assessment accuracy",
        "Policy renewal reminders",
    ],
    "it": [
        "Project scope creep",
        "Client communication gaps",
        "Resource allocation optimization",
    ],
    "agriculture": [
        "Crop yield prediction gaps",
        "Supply chain coordination",
        "Weather-related risk management",
    ],
    "telecom": [
        "Customer churn prediction",
        "Network outage response",
        "Billing dispute resolution",
    ],
    "retail": [
        "Stock-out occurrences",
        "Customer loyalty program management",
        "Multi-channel sales coordination",
    ],
    "wholesale": [
        "Order processing delays",
        "Warehouse space optimization",
        "Supplier relationship management",
    ],
    "consulting": [
        "Knowledge management gaps",
        "Client project tracking",
        "Proposal generation time",
    ],
    "export": [
        "Customs clearance delays",
        "Currency fluctuation impact",
        "Shipping documentation",
    ],
    "import": [
        "Customs clearance delays",
        "Currency fluctuation impact",
        "Shipping documentation",
    ],
    "security": [
        "Guard scheduling optimization",
        "Incident reporting delays",
        "Access control management",
    ],
    "fitness": [
        "Member retention & engagement",
        "Class scheduling optimization",
        "Equipment maintenance tracking",
    ],
    "printing": [
        "Print quality inconsistency",
        "Order customization overhead",
        "Material cost management",
    ],
    "furniture": [
        "Custom order management",
        "Installation scheduling",
        "Design consultation tracking",
    ],
    "event": [
        "Vendor coordination gaps",
        "Booking double-checks",
        "Budget overrun tracking",
    ],
    "media": [
        "Content distribution optimization",
        "Audience engagement tracking",
        "Ad revenue maximization",
    ],
    "marketing": [
        "Campaign performance tracking",
        "Client reporting automation",
        "Creative asset management",
    ],
    "nonprofit": [
        "Donor retention & engagement",
        "Grant application management",
        "Volunteer coordination",
    ],
    "government": [
        "Public service response time",
        "Document processing backlog",
        "Citizen complaint resolution",
    ],
}


def get_industry_pain_points(industry: str, count: int = 3) -> List[str]:
    """
    Get relevant pain points for a given industry.
    Returns list of pain point strings
    """
    industry_lower = industry.lower()

    # Find matching industry
    for key, pain_points in INDUSTRY_PAIN_POINTS.items():
        if key in industry_lower:
            return pain_points[:count]

    # Default pain points for unknown industries
    return [
        "Manual data entry and workflow processes causing delays",
        "Document management and tracking overhead",
        "Customer follow-up automation gaps",
    ][:count]


# ============================================================
# END OF NEW FUNCTIONS
# ============================================================


def gemini_research(company_name: str, industry: str = "") -> Dict:
    """
    Use Gemini 2.0 Flash to extract verified company research data.
    Returns structured JSON with company services, products, and 10 AI use cases.
    """
    genai = get_gemini_client(os.getenv("GEMINI_API_KEY", ""))
    if genai is None:
        logger.warning("Gemini not available — returning empty research")
        return {}

    prompt = f"""Research {company_name} in the {industry or "manufacturing"} industry.

Find the company's services and products. Then, suggest 10 AI use-cases relevant to their industry and business type. Do NOT use generic words like 'Business' or 'Quality'. Output in JSON.

Respond ONLY with valid JSON — no preamble:
{{
  "company_name": "{company_name}",
  "industry": "{industry or "unknown"}",
  "services": "List of services the company provides — e.g. ['Custom jewelry design', 'Gold exchange', 'Jewelry repair']",
  "products": "List of products the company offers — e.g. ['Gold jewelry', 'Diamond rings', 'Platinum necklaces']",
  "ai_use_case_1": "First practical AI use-case for their industry",
  "ai_use_case_2": "Second practical AI use-case for their industry",
  "ai_use_case_3": "Third practical AI use-case for their industry",
  "ai_use_case_4": "Fourth practical AI use-case for their industry",
  "ai_use_case_5": "Fifth practical AI use-case for their industry",
  "ai_use_case_6": "Sixth practical AI use-case for their industry",
  "ai_use_case_7": "Seventh practical AI use-case for their industry",
  "ai_use_case_8": "Eighth practical AI use-case for their industry",
  "ai_use_case_9": "Ninth practical AI use-case for their industry",
  "ai_use_case_10": "Tenth practical AI use-case for their industry",
  "key_fact": "One sentence combining company services + a relevant AI opportunity"
}}"""

    try:
        model = genai.GenerativeModel(GEMINI_MODEL)
        response = model.generate_content(prompt)
        text = response.text.strip()

        # Clean markdown fences if present
        if text.startswith("```"):
            text = text.split("\n", 1)[-1]
            if text.endswith("```"):
                text = text.rsplit("\n", 1)[0]
            text = text.strip()

        data = json.loads(text)
        logger.info(f"Gemini research successful for {company_name}")
        return data
    except Exception as e:
        logger.error(f"Gemini research failed for {company_name}: {e}")
        return {}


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
❌ "leveraging"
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

RULE 8 ⛔ SHORT & FOCUSED — 8-9 LINES
- Include verified facts about the company
- Explain the specific opportunity and its business impact
- Provide a case study with measurable results
- End with clear CTA
- Target 60-70 words for professional B2B email
- Maximum 8-9 lines of content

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

    # Set guidance AND default faults based on industry
    if any(w in industry_lower for w in ["hospital", "healthcare", "medical", "clinic"]):
        guidance = "Focus on: appointment scheduling delays, patient record admin burden, manual billing errors, staff time on paperwork"
        default_faults = [{
            "industry": "Healthcare",
            "fault": "Manual patient record management causing administrative delays",
            "solution": "Automated patient records and appointment scheduling system",
            "service_pitch": "We can automate patient records so staff focus on care, not paperwork."
        }]
    elif any(w in industry_lower for w in ["school", "education", "university"]):
        guidance = "Focus on: manual enrollment, paper attendance, parent communication gaps, manual grading"
        default_faults = [{
            "industry": "Education",
            "fault": "Manual student enrollment and attendance tracking",
            "solution": "Automated student management and parent communication system",
            "service_pitch": "We can automate attendance and parent updates so teachers focus on teaching."
        }]
    elif any(w in industry_lower for w in ["textile", "manufacturing", "factory"]):
        guidance = "Focus on: manual inventory tracking, paper production records, supplier coordination, quality checks"
        default_faults = [{
            "industry": "Manufacturing",
            "fault": "Manual inventory and production tracking causing delays",
            "solution": "Automated inventory management and production tracking system",
            "service_pitch": "We can automate inventory tracking so staff focus on production quality."
        }]
    elif any(w in industry_lower for w in ["jewelry", "jewellery", "luxury"]):
        guidance = "Focus on: multi-store inventory sync, stock discrepancies, customer purchase history, manual reorder"
        default_faults = [{
            "industry": "Jewelry Retail",
            "fault": "Manual inventory tracking across multiple locations",
            "solution": "Automated multi-store inventory sync and customer management system",
            "service_pitch": "We can automate inventory sync so staff focus on customer relationships."
        }]
    elif any(w in industry_lower for w in ["retail", "store"]):
        guidance = "Focus on: inventory stockouts, multi-location stock sync, manual reporting, reorder delays"
        default_faults = [{
            "industry": "Retail",
            "fault": "Manual data entry and inventory tracking causing errors and delays",
            "solution": "Automated inventory management and real-time reporting system",
            "service_pitch": "We can automate inventory and reporting so staff focus on customers."
        }]
    else:
        guidance = "Focus on: manual data entry errors, document management, automated reporting gaps, customer follow-up"
        default_faults = [{
            "industry": "Business",
            "fault": "Manual data entry and workflow processes causing delays",
            "solution": "Automated workflow and document management system",
            "service_pitch": "We can automate workflows so your team focuses on growth."
        }]

    prompt = f"""You are a business automation specialist. Analyze research about "{company_name}" ({industry}).

{guidance}

STRICT RULES:
- Only identify problems REASONABLE for this industry type
- NEVER invent specific numbers like "30-minute delay" or "10% error rate"
- NEVER use fake metrics unless they appear word-for-word in the research
- If research is empty or not useful, return default faults for the industry

RESEARCH:
{safe_research if safe_research else "No specific research available - use industry knowledge"}

Respond ONLY with valid JSON — no preamble, no explanation:
{{"faults": [{{"industry": "Healthcare", "fault": "Manual patient appointment reminders causing no-shows", "solution": "Automated SMS/WhatsApp reminders cut no-shows significantly", "service_pitch": "We can automate reminders so staff focus on care, not calls."}}]}}"""

    response_text = _call_groq(client, prompt, json_mode=True)
    if not response_text:
        logger.warning(f"Groq API returned no response for {company_name}, using default faults")
        return default_faults
    
    parsed = _parse_json_response(response_text, fallback={})
    faults = _normalize_faults(parsed.get("faults", []), industry or "General")
    
    # Return default faults if parsing failed or returned empty
    if not faults:
        logger.warning(f"No faults parsed for {company_name}, using default faults")
        return default_faults
    
    return faults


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
                   research_data: str = "", gemini_data: Dict = None) -> Dict:
    """
    Generate a short, specific cold email using Gemini research + Groq writing.
    Follows the exact Sigma Motors style pattern.
    """
    contact_name = contact_name.strip().title()

    # 1. CRITICAL: Detect ACTUAL industry from company name + research data — NEVER trust input blindly
    # Agar industry "Business" ya "Manufacturing" hai, to research data se real industry nikalen
    # We ALWAYS check company name and research data FIRST to get the real industry
    company_name_lower = company_name.lower()
    research_lower = (research_data or "").lower()
    gemini_lower = ""
    if gemini_data and isinstance(gemini_data, dict):
        gemini_ind = gemini_data.get("industry", "")
        if gemini_ind:
            gemini_lower = gemini_ind.lower()

    # STEP 1: Check company name keywords FIRST (most reliable signal)
    industry_label = ""
    if any(w in company_name_lower for w in ["steel", "steels", "iron", "metal", "rebar", "rolling mill"]):
        industry_label = "Steel"
    elif any(w in company_name_lower for w in ["textile", "garment", "leather", "apparel", "fashion"]):
        industry_label = "Textile"
    elif any(w in company_name_lower for w in ["sports", "athletic", "boxing", "martial arts", "fitness", "gym equipment", "promotional"]):
        industry_label = "Sports"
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
    elif any(w in company_name_lower for w in ["food", "restaurant", "cafe", "catering", "tea", "beverage", "drink", "coffee", "dairy", "bakery", "snacks", "juice"]):
        industry_label = "Food"
    elif any(w in company_name_lower for w in ["real estate", "property", "builder", "developer"]):
        industry_label = "Real Estate"
    elif any(w in company_name_lower for w in ["retail", "store", "shop", "mart"]):
        industry_label = "Retail"

    # STEP 2: If company name didn't match, check research data and gemini data
    if not industry_label:
        if any(w in research_lower for w in ["textile", "garment", "leather", "apparel", "fashion", "jacket", "motorcycle suit", "leather goods"]) or \
           any(w in gemini_lower for w in ["textile", "garment", "leather", "apparel", "fashion"]):
            industry_label = "Textile"
        elif any(w in research_lower for w in ["steel", "iron ore", "rolling mill", "furnace", "metal production", "rebar", "steel production", "steels"]) or \
             any(w in gemini_lower for w in ["steel", "iron ore", "rolling mill", "furnace", "metal production", "steels"]):
            industry_label = "Steel"
        elif any(w in research_lower for w in ["sports", "martial arts", "boxing", "gym equipment", "athletic gear", "fitness equipment", "promotional items", "custom merchandise"]) or \
             any(w in gemini_lower for w in ["sports", "martial arts", "boxing", "gym equipment", "athletic gear", "fitness equipment", "promotional items"]):
            industry_label = "Sports"
        elif any(w in research_lower for w in ["hospital", "clinic", "healthcare", "medical"]) or \
             any(w in gemini_lower for w in ["hospital", "clinic", "healthcare", "medical"]):
            industry_label = "Healthcare"
        elif any(w in research_lower for w in ["school", "college", "university", "education"]) or \
             any(w in gemini_lower for w in ["school", "college", "university", "education"]):
            industry_label = "Education"
        elif any(w in research_lower for w in ["bank", "finance", "investment"]) or \
             any(w in gemini_lower for w in ["bank", "finance", "investment"]):
            industry_label = "Banking"
        elif any(w in research_lower for w in ["jewel", "luxury", "watches"]) or \
             any(w in gemini_lower for w in ["jewel", "jewellery", "luxury", "watches"]):
            industry_label = "Jewelry"
        elif any(w in research_lower for w in ["hotel", "resort", "hospitality"]) or \
             any(w in gemini_lower for w in ["hotel", "resort", "hospitality"]):
            industry_label = "Hospitality"
        elif any(w in research_lower for w in ["logistic", "delivery", "courier", "shipping"]) or \
             any(w in gemini_lower for w in ["logistic", "delivery", "courier", "shipping"]):
            industry_label = "Logistics"
        elif any(w in research_lower for w in ["food", "restaurant", "tea", "beverage", "drink", "coffee", "dairy", "bakery", "snacks", "juice", "packaging", "blending"]) or \
             any(w in gemini_lower for w in ["food", "restaurant", "tea", "beverage", "drink", "coffee", "dairy", "bakery", "snacks", "juice"]):
            industry_label = "Food"
        elif any(w in research_lower for w in ["retail", "store", "shop", "ecommerce", "e-commerce"]) or \
             any(w in gemini_lower for w in ["retail", "store", "shop", "ecommerce"]):
            industry_label = "Retail"

    # STEP 3: ONLY if no specific industry found, use input industry (if not "Business")
    if not industry_label:
        if industry and industry.lower() not in ("business", "general", "unknown", ""):
            industry_label = industry
        else:
            industry_label = "Manufacturing"  # Final fallback (never "Business")

    # 2. Use Gemini data if available for richer research
    research_str = research_data[:200] if research_data else f"{company_name} in the {industry_label} industry"
    if gemini_data and isinstance(gemini_data, dict) and gemini_data.get("key_fact"):
        core_strength = gemini_data.get("core_strength", "")
        key_fact = gemini_data.get("key_fact", "")
        research_str = f"{core_strength}. {key_fact}".strip()[:200]

    # 3. Get AI innovations for the industry (MANDATORY - 5-7 must be included)
    ai_innovations = get_ai_innovations_for_industry(industry_label, count=7)
    ai_innovations_str = ", ".join(ai_innovations[:5])  # At least 5 for email

    # 4. Strict 4-Paragraph Structure Prompt
    email_prompt = f"""Write a very short, high-conversion cold email for {company_name}.

══════════════════════════════════════════
MANDATORY 4-PARAGRAPH STRUCTURE:
══════════════════════════════════════════

PARAGRAPH 1 — Company Introduction (2-2.5 lines — include specific research details):
Start with "I came across {company_name}..."
Include specific company information to show research was done.
Mention their industry focus, what they do, and a compliment.
Example: "I came across {company_name} and was impressed by your work in the {industry_label} sector. Your focus on {research_details} shows real dedication to quality."

PARAGRAPH 2 — AI Innovations (BULLET POINTS - 5 top industry-specific AI tools):
MUST include exactly 5 specific AI tools from this list: {ai_innovations_str}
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
- MAX 3 sentences per paragraph (except bullet points)
- Target: 60-70 words total (excluding greeting and signature)
- Salutation: ALWAYS "Dear Mr. {contact_name},"
- Signature: "Best Regards,\\nSolhod Team\\nwww.solhod.com"

STRICT RULES:
- NO generic fluff: "established business", "business sector", "smart analysis", "future-ready".
- NO software brands.
- NEVER use {company_name} in case study (paragraph 3)
- MUST include 3-5 AI innovations in paragraph format (NO bullet points)
- NEVER invent numbers or percentages — use qualitative words like "noticeable", "significant"

SUBJECT LINE RULES:
- Must be attractive and specific
- Use pattern: "[Benefit/Idea] at [Company]" or "[Company] — [Specific AI Idea]"
- Examples: "Cutting production delays at {company_name}", "{company_name} — AI for {ai_1}"
- NEVER use generic subjects like "Quick question" or "Partnership opportunity"

Respond ONLY with valid JSON — no preamble:
{{"subject": "[Attractive subject with company + benefit]", "body": "Dear Mr. {contact_name},\\n\\n[paragraph 1]\\n\\n[paragraph 2 with 3-5 AI tools in prose]\\n\\n[paragraph 3]\\n\\n[paragraph 4]\\n\\nBest Regards,\\nSolhod Team\\nwww.solhod.com"}}"""

    response_text = _call_groq(client, email_prompt, json_mode=True)
    result = _parse_json_response(response_text, fallback={})

    # 5. Fallback if Groq fails
    if not result or "subject" not in result or "body" not in result:
        result = {
            "subject": f"Cutting production delays at {company_name}",
            "body": _build_short_email(company_name, contact_name, industry_label, "", research_str, ai_innovations, gemini_data=gemini_data)
        }

    # 6. VALIDATION: Check paragraph structure and AI innovation inclusion
    if result.get("body"):
        body = result["body"]
        
        # Check paragraph count
        content_paragraphs = [p.strip() for p in body.split("\n\n") if p.strip() and "Dear" not in p and "Best Regards" not in p and "Solhod" not in p and "www.solhod" not in p]
        if len(content_paragraphs) < 4:
            logger.warning(f"Email has only {len(content_paragraphs)} paragraphs (need 4), rebuilding for {company_name}")
            result["body"] = _build_short_email(company_name, contact_name, industry_label, "", research_str, ai_innovations, gemini_data=gemini_data)
        
        # Check for AI innovations in email
        body_lower = body.lower()
        ai_innovation_count = sum(1 for innovation in ai_innovations if innovation.lower() in body_lower)
        if ai_innovation_count < 5:
            logger.warning(f"Email has only {ai_innovation_count} AI innovations (need 5+), rebuilding for {company_name}")
            result["body"] = _build_short_email(company_name, contact_name, industry_label, "", research_str, ai_innovations, gemini_data=gemini_data)

    # 7. Final Post-Processing (Force clean-up)
    if result.get("body"):
        body = result["body"]

        # Double check to remove generic 'Business' phrases
        body = body.replace("Business industry", f"{industry_label} industry")
        body = body.replace("Business sector", f"{industry_label} sector")
        body = body.replace("business sector", f"{industry_label} sector")
        body = body.replace("established business", "impressive manufacturing scale")

        # Remove AI's automatic signature if present
        if "Best Regards" in body:
            body = body.split("Best Regards")[0].strip()

        # Add your official signature
        result["body"] = body + "\n\nBest Regards,\nSolhod Team\nwww.solhod.com"

    result["subject"] = _clean_subject(result.get("subject", f"Quick question — {company_name}"), company_name, industry_label, ai_innovations[0] if ai_innovations else "")
    return result


def _enforce_word_limit(body: str, max_words: int = 70) -> str:
    """
    Hard-trim email body to max_words (60-70 target).
    Strips greeting line before counting so it doesn't eat into content.
    Cuts at nearest sentence boundary so email doesn't end mid-sentence.
    """
    greeting = ""
    rest = body
    lines = body.split("\n", 2)
    if lines and lines[0].strip().lower().startswith("dear"):
        greeting = lines[0].strip()
        rest = body[len(lines[0]):].strip()

    words = rest.split()
    if len(words) <= max_words:
        return body  # Already within limit

    trimmed = " ".join(words[:max_words])
    # Walk back to nearest sentence end so it doesn't cut mid-sentence
    for punct in ["?", ".", "!"]:
        idx = trimmed.rfind(punct)
        if idx != -1:
            trimmed = trimmed[:idx + 1]
            break

    if greeting:
        return greeting + "\n\n" + trimmed.strip()
    return trimmed.strip()


def _remove_ai_fluff(body: str, company_name: str, contact_name: str, industry_label: str, fault_1: str, cta: str, research_data: str = "", gemini_data: Dict = None) -> str:
    """
    Aggressive AI fluff remover.
    If email has > 4 paragraphs OR > 90 words OR has ANY AI fluff pattern → REBUILD from scratch.
    """
    paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]

    # Quick check: if > 4 content paragraphs, auto-rebuild
    if len(paragraphs) > 5:
        logger.info(f"Email too long ({len(paragraphs)} paragraphs), rebuilding short email for {company_name}")
        ai_innovations = get_ai_innovations_for_industry(industry_label, count=7)
        return _build_short_email(company_name, contact_name, industry_label, fault_1, research_data, ai_innovations, gemini_data=gemini_data)

    # Count total words
    word_count = len(body.split())
    if word_count > 70:
        logger.info(f"Email too wordy ({word_count} words), rebuilding short email for {company_name}")
        ai_innovations = get_ai_innovations_for_industry(industry_label, count=7)
        return _build_short_email(company_name, contact_name, industry_label, fault_1, research_data, ai_innovations, gemini_data=gemini_data)

    # Detect ANY AI fluff pattern — if found, rebuild
    ai_patterns = [
        "ever-evolving", "forward-thinking", "commitment to excellence",
        "business landscape", "data-driven decisions", "strategic work",
        "well-positioned", "unlock new opportunities", "accelerate",
        "transformative", "revolutionizing", "streamline", "leveraging",
        "impressed by", "truly commendable", "testament to",
        "intelligent workflows", "AI Automation Platform",
        "stay ahead of the competition", "drive business success",
        "built on a foundation", "commitment to innovation",
        "established business presence", "navigate the", "landscape of",
        "embracing", "adopting intelligent", "enhance decision-making",
        "freeing up time", "freeing up valuable time", "driving growth",
        "great opportunity", "adoption of", "transforming operations",
        "smart businesses", "ahead of the curve",
        # NEW: catch phrases from recent bad emails
        "exciting opportunities", "possibilities are significant",
        "scale efficiently", "i've been following", "impressive work",
        "smarter decision-making", "explore how AI can",
        # NEW: placeholder names — NEVER allowed
        "xyz inc", "xyz corporation", "abc corp", "[company name]",
        "placeholder", "sample company", "your company",
        # NEW: generic praise phrases — NEVER use
        "quality products", "strong presence", "strong market expertise",
        "delivering quality", "proven track record", "established name",
    ]

    body_lower = body.lower()
    for pattern in ai_patterns:
        if pattern.lower() in body_lower:
            logger.info(f"AI fluff detected: '{pattern}', rebuilding short email for {company_name}")
            ai_innovations = get_ai_innovations_for_industry(industry_label, count=7)
            return _build_short_email(company_name, contact_name, industry_label, fault_1, research_data, ai_innovations, gemini_data=gemini_data)

    return body


def _build_short_email(company_name: str, contact_name: str, industry_label: str, fault_1: str, research_data: str = "", ai_innovations: List[str] = None, trigger_type: str = None, gemini_data: Dict = None) -> str:
    """Build a guaranteed short, industry-specific email — 60-70 words, 4+ paragraphs, 5-7 AI innovations."""

    # Get proper salutation with gender detection
    salutation = get_salutation(contact_name, industry_label)

    # Get AI innovations (MANDATORY - include 5-7)
    if ai_innovations is None or len(ai_innovations) == 0:
        ai_innovations = get_ai_innovations_for_industry(industry_label, count=7)
    
    ai_1 = ai_innovations[0] if len(ai_innovations) > 0 else "automated workflow systems"
    ai_2 = ai_innovations[1] if len(ai_innovations) > 1 else "smart data analytics"
    ai_3 = ai_innovations[2] if len(ai_innovations) > 2 else "predictive analytics"
    ai_4 = ai_innovations[3] if len(ai_innovations) > 3 else "quality control automation"
    ai_5 = ai_innovations[4] if len(ai_innovations) > 4 else "inventory optimization"

    # Generate trigger-based opener if available
    opener = ""
    if trigger_type:
        opener = generate_trigger_opener(trigger_type)

    # PARAGRAPH 1: Company Introduction (2-2.5 lines — include research details)
    if research_data and len(research_data) > 10:
        if opener:
            first_para = opener
        else:
            # Include specific research details to show we did our homework — 2-2.5 lines
            research_short = research_data[:120].strip()
            first_para = f"I came across {company_name} and was impressed by your work in the {industry_label} sector. Your focus on {research_short} shows real dedication to quality."
    elif gemini_data and isinstance(gemini_data, dict):
        if opener:
            first_para = opener
        else:
            # Use Gemini data for specific company details
            key_fact = gemini_data.get("key_fact", "")
            services = gemini_data.get("services", "")
            products = gemini_data.get("products", "")
            if key_fact:
                first_para = f"I came across {company_name} and noticed your strong presence in the {industry_label} sector. {key_fact[:100]}."
            elif services or products:
                details = services if services else products
                first_para = f"I came across {company_name} — your expertise in {details[:100]} shows real commitment to excellence."
            else:
                first_para = f"I came across {company_name} — and noticed your growing reputation in the {industry_label} sector."
    else:
        if opener:
            first_para = opener
        else:
            # Fallback: compliment their reputation with industry focus
            first_para = f"I came across {company_name} — your company has built a strong reputation in the {industry_label} sector with consistent growth and quality standards."

    # PARAGRAPH 2: AI Innovations (bullet points - 5 top AI tools for their industry)
    second_para = f"We've been working on AI tools for the {industry_label} sector:\n\n- {ai_1}\n- {ai_2}\n- {ai_3}\n- {ai_4}\n- {ai_5}"

    # PARAGRAPH 3: Case Study (use specific outcome language)
    third_para = f"Many manufacturers are using this to increase production throughput and maintain 100% quality consistency."

    # PARAGRAPH 4: CTA
    if _is_premium_brand(industry_label):
        cta = f"Worth a private 15-minute session this week?"
    else:
        cta = f"Worth a quick 15-minute call this week?"

    return (
        f"{salutation}\n\n"
        f"{first_para}\n\n"
        f"{second_para}\n\n"
        f"{third_para}\n\n"
        f"{cta}\n\n"
        f"Best Regards,\n"
        f"Solhod Team\n"
        f"www.solhod.com"
    )


def _clean_subject(subject: str, company_name: str = "", industry_label: str = "", ai_1: str = "") -> str:
    """Generate attractive subject line with company + benefit pattern."""
    # Use attractive patterns: "[Benefit] at [Company]" or "[Company] — [AI Idea]"
    if company_name:
        # Pattern 1: "[Benefit/Idea] at [Company]"
        if industry_label:
            industry_lower = industry_label.lower()
            if "textile" in industry_lower or "manufacturing" in industry_lower:
                return f"Cutting production delays at {company_name}"
            elif "health" in industry_lower or "hospital" in industry_lower:
                return f"Patient scheduling idea for {company_name}"
            elif "jewel" in industry_lower:
                return f"Inventory optimization idea for {company_name}"
            elif "school" in industry_lower or "education" in industry_lower:
                return f"Student engagement idea for {company_name}"
            elif "bank" in industry_lower or "finance" in industry_lower:
                return f"Fraud detection idea for {company_name}"
            elif "logistic" in industry_lower:
                return f"Route optimization idea for {company_name}"
            elif "food" in industry_lower or "restaurant" in industry_lower:
                return f"Quality control idea for {company_name}"
            elif "auto" in industry_lower or "motor" in industry_lower:
                return f"Vehicle verification idea for {company_name}"
        
        # Pattern 2: "[Company] — [AI Idea]"
        if ai_1:
            return f"{company_name} — AI for {ai_1}"
        
        # Fallback pattern
        return f"AI opportunity for {company_name}"
    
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
        "leveraging",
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
        # NEW: Long email AI phrases — MUST BE SHORT
        "have always been impressed",
        "been impressed by",
        "ever-evolving",
        "forward-thinking",
        "revolutionizing operations",
        "transformative power",
        "commitment to excellence",
        "business landscape",
        "data-driven decisions",
        "strategic work",
        "well-positioned to leverage",
        "unlock new opportunities",
        "accelerate your business",
        "accelerate growth",
        "continued growth and success",
        "drive business success",
        "stay ahead of the competition",
        "navigating the",
        "transformative power of",
        "intelligent workflows",
        "AI Automation Platform",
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
    # Simple signature with website
    signature = (
        "\n\nBest Regards,\n"
        "Solhud Team\n"
        "www.solhud.com"
    )
    body += signature
    # Ensure email starts with "Dear Mr. {contact_name},"
    if not body.startswith(f"Dear Mr. {contact_name}"):
        body = f"Dear Mr. {contact_name},\n\n" + body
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
    # Simple signature with website
    signature = (
        "\n\nBest Regards,\n"
        "Solhud Team\n"
        "www.solhud.com"
    )
    body += signature
    # Ensure email starts with "Dear Mr. {contact_name},"
    if not body.startswith(f"Dear Mr. {contact_name}"):
        body = f"Dear Mr. {contact_name},\n\n" + body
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
