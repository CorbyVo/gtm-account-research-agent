"""Rule-based scoring of researched companies (no API calls)."""

HIGH_PRESSURE = {
    "banking", "insurance", "financial_services", "healthcare", "pharmaceuticals",
    "energy", "water_and_waste", "telecommunications", "transport_and_logistics",
    "public_sector",
}

MEDIUM_PRESSURE = {
    "technology", "medical_technology", "manufacturing", "automotive", "chemicals",
    "food_and_agriculture",
}

EU_COUNTRIES = {
    "Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Czech Republic",
    "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary",
    "Ireland", "Italy", "Latvia", "Lithuania", "Luxembourg", "Malta", "Netherlands",
    "Poland", "Portugal", "Romania", "Slovakia", "Slovenia", "Spain", "Sweden",
}


def score_size(employees):
    if employees is None or employees < 50:
        return 0
    if employees < 250:
        return 15
    if employees < 1000:
        return 25
    if employees < 5000:
        return 35
    return 40


def score_industry(category):
    if category in HIGH_PRESSURE:
        return 35
    if category in MEDIUM_PRESSURE:
        return 20
    return 0 # 0 does not mean a company has no phishing risk


def score_region(country):
    if country in EU_COUNTRIES:
        return 25
    if country == "Switzerland":
        return 10
    return 0


def get_tier(score):
    if score >= 75:
        return "A"
    if score >= 50:
        return "B"
    return "C"


NEXT_STEPS = {
    "A": "Contact the head of IT security",
    "B": "Check fit, then contact IT or HR",
    "C": "Low priority, revisit later",
}

def describe_size(employees):
    if employees is None:
        return "Size unknown"
    if employees < 250:
        label = "Small company"
    elif employees < 1000:
        label = "Mid-size company"
    elif employees < 5000:
        label = "Large company"
    else:
        label = "Very large company"
    return f"{label} ({employees:,} employees)"


def describe_industry(category):
    name = category.replace("_", " ") if category else "unknown industry"
    if category in HIGH_PRESSURE:
        return f"{name} (high security pressure)"
    if category in MEDIUM_PRESSURE:
        return f"{name} (medium security pressure)"
    return name


def describe_region(country):
    if country in EU_COUNTRIES:
        return f"{country} (EU)"
    return country or "unknown country"


def score_company(record):
    employees = record.get("employee_count")
    category = record.get("industry_category")
    country = record.get("country")

    score = score_size(employees) + score_industry(category) + score_region(country)
    tier = get_tier(score)

    reason = f"{describe_size(employees)}; {describe_industry(category)}; {describe_region(country)}"

    return {
        "company_name": record.get("company_name"),
        "domain": record.get("domain"),
        "score": score,
        "employee_count": employees,
        "tier": tier,
        "reason": reason,
        "next_step": NEXT_STEPS[tier],
    }


# Quick test: runs only with "python scoring.py", not on import
if __name__ == "__main__":
    bank = {"company_name": "Big Bank", "employee_count": 90000,
            "industry_category": "banking", "country": "Germany"}
    bakery = {"company_name": "Small Bakery", "employee_count": 12,
              "industry_category": "other", "country": "Germany"}
    print(score_company(bank))
    print(score_company(bakery))