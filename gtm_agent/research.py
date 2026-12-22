import anthropic
from dotenv import load_dotenv

load_dotenv()

MODEL = "claude-haiku-5-5"
client = anthropic.Anthropic()

TEXT_OR_NULL = {"type": ["string", "null"]}

SAVE_TOOL = {
    "name": "save_research",
    "description": "Save the research result. Call once, after searching.",
    "input_schema": {
        "type": "object",
        "properties": {
            "employee_count": {"type": ["integer", "null"]},
            "industry": TEXT_OR_NULL,
            "industry_category": {
                "type": "string",
                "enum": [
                    "banking","insurance","financial_services","healthcare","pharmaceuticals", "real_estate",
                    "medical_technology","energy","water_and_waste","telecommunications","technology",
                    "manufacturing","automotive","chemicals","construction", "transport_and_logistics",
                    "retail_and_ecommerce", "food_and_agriculture","media_and_entertainment", "public_sector",
                    "professional_services", "hospitality_and_tourism", "education", 
                    "other",
                ],
            },
            "country": TEXT_OR_NULL,
            "parent_company": TEXT_OR_NULL,
            "subsidiaries": {"type": "array", "items": {"type": "string"}},
            "sources": {"type": "array", "items": {"type": "string"}},
            "confidence": {"type": "string", "enum": ["low", "medium", "high"]},
            
        },
        "required": ["employee_count", "industry", "industry_category", "country", "parent_company",
                     "subsidiaries", "sources", "confidence"],
    },
}

SEARCH_TOOL = {"type": "web_search_20250305", "name": "web_search", "max_uses": 3}


def research_company(name, domain):
    prompt = (
        f"Research the company {name} (website: {domain}), then call "
        "save_research. Use null if you can't find a value; don't guess. "
        "List at most 5 main subsidiaries and the source URLs you used."
    )
    messages = [{"role": "user", "content": prompt}]

    for _ in range(3):
        response = client.messages.create(
            model=MODEL,
            max_tokens=4000,
            tools=[SEARCH_TOOL, SAVE_TOOL],
            messages=messages,
        )
        print("Usage:", response.usage)
        if response.stop_reason != "pause_turn":
            break
        messages.append({"role": "assistant", "content": response.content})

    for block in response.content:
        if block.type == "tool_use" and block.name == "save_research":
            missing = [k for k in SAVE_TOOL["input_schema"]["required"]
                       if k not in block.input]
            if missing:
                raise ValueError(f"Missing fields: {missing}")
            
            allowed = SAVE_TOOL["input_schema"]["properties"]["industry_category"]["enum"]
            if block.input["industry_category"] not in allowed:
                raise ValueError("Invalid industry category")
            if not block.input["sources"]:
                raise ValueError("No sources")
            
            return {"company_name": name, "domain": domain, **block.input}

    raise ValueError(f"No result, stop reason: {response.stop_reason}")