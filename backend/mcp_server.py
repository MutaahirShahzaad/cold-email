import os
import logging
from fastmcp import FastMCP
from dotenv import load_dotenv

# Import our existing logic
import research
import ai_handler
import sheets_handler
import email_handler

load_dotenv()

# Initialize FastMCP Server
mcp = FastMCP("Cold Email Outreach Agent")

# --- TOOLS ---

@mcp.tool()
def research_company_tool(company_name: str, max_results: int = 5) -> str:
    """
    Research a company using Tavily to find services, products, and business details.
    Focuses on services the company provides and products they offer for personalized outreach.
    Use this before identifying AI opportunities or writing emails.
    """
    return research.research_company(company_name, max_results)

@mcp.tool()
def identify_bottlenecks_tool(company_name: str, research_data: str, industry: str = "") -> str:
    """
    Analyzes company's services/products to identify AI automation opportunities.
    Suggests 10 industry-specific AI innovations and tools that could benefit their business operations.
    Returns structured JSON with 10 AI use cases and solutions based on their services and products.
    """
    client = ai_handler.get_groq_client(os.getenv("GROQ_API_KEY"))
    faults = ai_handler.identify_faults_and_solutions(client, company_name, research_data, industry)
    import json
    return json.dumps(faults, indent=2)

@mcp.tool()
def generate_outreach_email_tool(company_name: str, contact_name: str, faults_json: str, industry: str = "", research_data: str = "") -> str:
    """
    Generate a personalized cold email based on 10 AI use cases and services/products research.
    Targets 60-70 words with 10-rule email critique validation.
    """
    import json
    faults = json.loads(faults_json)
    client = ai_handler.get_groq_client(os.getenv("GROQ_API_KEY"))
    sender_name = os.getenv("SENDER_NAME", "AI Assistant")
    email_data = ai_handler.generate_email(
        client, company_name, contact_name, faults, 
        industry=industry, sender_name=sender_name, research_data=research_data
    )
    return json.dumps(email_data, indent=2)

@mcp.tool()
def send_email_tool(recipient: str, subject: str, body: str) -> str:
    """
    Send an email via SMTP.
    """
    success = email_handler.send_email(
        os.getenv("SMTP_SERVER", "smtp.gmail.com"),
        int(os.getenv("SMTP_PORT", 587)),
        os.getenv("SENDER_EMAIL"),
        os.getenv("SENDER_PASSWORD"),
        recipient,
        subject,
        body
    )
    return "Email sent successfully" if success else "Failed to send email"

# --- RESOURCES ---

@mcp.resource("config://app-env")
def get_config_resource() -> str:
    """Returns the current public configuration (minus secrets)."""
    return f"Sender: {os.getenv('SENDER_NAME')}\nEmail: {os.getenv('SENDER_EMAIL')}\nMode: MCP Enabled"

if __name__ == "__main__":
    # Start the MCP server on stdio (default for local clients like Claude Desktop/Cursor)
    mcp.run()
