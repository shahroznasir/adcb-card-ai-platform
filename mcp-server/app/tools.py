from typing import Optional
from app.card_loader import load_cards
from app.search import (
    normalize_cards,
    get_unique_categories,
    filter_by_type,
    filter_by_type_and_category,
    get_card_by_id
)

def list_card_categories() -> str:
    """
    List all unique card categories available on the server.
    Returns a comma-separated list of categories (e.g. cashback, travel, rewards).
    """
    raw_cards = load_cards()
    cards = normalize_cards(raw_cards)
    categories = get_unique_categories(cards)
    return ", ".join(categories)
def get_cards_by_type(card_type: str) -> str:
    """
    Get all cards filtered by type.
    Args:
        card_type (str): The type of cards to retrieve ('credit' or 'debit').
    """
    raw_cards = load_cards()
    cards = normalize_cards(raw_cards)
    filtered = filter_by_type(cards, card_type)
    if not filtered:
        return f"No cards found for type: '{card_type}'"
    return "\n".join([f"- {c.title} (ID: {c.id})\n  ![{c.title}]({c.image_url})" for c in filtered])
def search_cards(card_type: Optional[str] = None, category: Optional[str] = None) -> str:
    """
    Search and filter cards by card type and/or category.
    Args:
        card_type (Optional[str]): Filter by card type ('credit' or 'debit').
        category (Optional[str]): Filter by category (e.g. 'travel', 'cashback', 'rewards').
    """
    raw_cards = load_cards()
    cards = normalize_cards(raw_cards)
    filtered = filter_by_type_and_category(cards, card_type, category)
    if not filtered:
        return f"No cards found matching type: '{card_type}' and category: '{category}'"
    lines = []
    for c in filtered:
        benefits_summary = ", ".join(c.benefits[:2])
        lines.append(f"- {c.title} (ID: {c.id})\n  ![{c.title}]({c.image_url})\n  Category: {c.category}\n  Type: {c.card_type}\n  Key Benefits: {benefits_summary}...")
    return "\n".join(lines)
def get_card_details(card_id: str) -> str:
    """
    Get the full details of a specific card including all benefits by its ID.
    Args:
        card_id (str): The unique ID of the card.
    """
    raw_cards = load_cards()
    cards = normalize_cards(raw_cards)
    card = get_card_by_id(cards, card_id)
    if not card:
        return f"Card with ID '{card_id}' not found."
    benefits_str = "\n".join([f"  - {b}" for b in card.benefits])
    return (
        f"Title: {card.title}\n"
        f"ID: {card.id}\n"
        f"Type: {card.card_type}\n"
        f"Category: {card.category}\n"
        f"Image: ![{card.title}]({card.image_url})\n"
        f"Benefits:\n{benefits_str}"
    )

def check_eligibility(card_id: str, monthly_salary: float, age: int) -> str:
    """
    Check if an applicant meets the minimum age and salary requirements for a specific card.
    Args:
        card_id (str): The unique ID of the card.
        monthly_salary (float): The applicant's monthly salary in AED.
        age (int): The applicant's age in years.
    """
    raw_cards = load_cards()
    cards = normalize_cards(raw_cards)
    card = get_card_by_id(cards, card_id)
    if not card:
        return f"Card with ID '{card_id}' not found."
    
    if age < 21:
        return "Application declined: The minimum age requirement for ADCB cards is 21 years."
    
    if monthly_salary < card.min_salary:
        return (
            f"Application declined: The minimum monthly salary requirement for {card.title} "
            f"is AED {card.min_salary:,.2f}. Your monthly salary is AED {monthly_salary:,.2f}."
        )
    
    return (
        f"Congratulations! You meet the basic eligibility criteria (Age: {age}, Salary: AED {monthly_salary:,.2f}) "
        f"for the {card.title}."
    )

def compare_cards(card_ids: list[str]) -> str:
    """
    Compare multiple credit/debit cards side-by-side on details like category, annual fee, minimum salary, and top benefits.
    Args:
        card_ids (list[str]): List of unique card IDs to compare.
    """
    raw_cards = load_cards()
    cards = normalize_cards(raw_cards)
    
    comparison_list = []
    for c_id in card_ids:
        card = get_card_by_id(cards, c_id)
        if card:
            comparison_list.append(card)
            
    if not comparison_list:
        return "No valid cards found for comparison."
        
    # Build markdown comparison table
    headers = ["Feature"] + [c.title for c in comparison_list]
    separator = ["---"] * len(headers)
    
    rows = [
        ["ID"] + [c.id for c in comparison_list],
        ["Type"] + [c.card_type.capitalize() for c in comparison_list],
        ["Category"] + [c.category.capitalize() for c in comparison_list],
        ["Min. Salary"] + [f"AED {c.min_salary:,.0f}" if c.min_salary > 0 else "No minimum" for c in comparison_list],
        ["Annual Fee"] + [c.annual_fee for c in comparison_list],
        ["Key Benefits"] + [", ".join(c.benefits[:2]) + "..." for c in comparison_list]
    ]
    
    table_lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(separator) + " |"
    ]
    for row in rows:
        table_lines.append("| " + " | ".join(row) + " |")
        
    return "\n".join(table_lines)

def calculate_savings(
    card_id: str,
    supermarket_spend: float = 0.0,
    dining_spend: float = 0.0,
    fuel_spend: float = 0.0,
    utilities_spend: float = 0.0
) -> str:
    """
    Calculate estimated monthly/annual rewards or cashback for a card based on monthly spending habits in AED.
    Args:
        card_id (str): The unique ID of the card.
        supermarket_spend (float): Monthly supermarket spend in AED.
        dining_spend (float): Monthly dining spend in AED.
        fuel_spend (float): Monthly fuel spend in AED.
        utilities_spend (float): Monthly utility bills spend in AED.
    """
    raw_cards = load_cards()
    cards = normalize_cards(raw_cards)
    card = get_card_by_id(cards, card_id)
    if not card:
        return f"Card with ID '{card_id}' not found."
        
    total_monthly_spend = supermarket_spend + dining_spend + fuel_spend + utilities_spend
    
    if card.id == "credit-cashback":
        # rates: supermarket 3%, dining 6%, fuel 5%, utilities 1%
        supermarket_cb = supermarket_spend * 0.03
        dining_cb = dining_spend * 0.06
        fuel_cb = fuel_spend * 0.05
        utilities_cb = utilities_spend * 0.01
        
        total_monthly_cashback = supermarket_cb + dining_cb + fuel_cb + utilities_cb
        total_annual_cashback = total_monthly_cashback * 12
        
        return (
            f"### Estimated Cashback Summary for {card.title}:\n"
            f"- **Monthly Spending**: AED {total_monthly_spend:,.2f}\n"
            f"- **Supermarket Cashback (3%)**: AED {supermarket_cb:,.2f}\n"
            f"- **Dining Cashback (6%)**: AED {dining_cb:,.2f}\n"
            f"- **Fuel Cashback (5%)**: AED {fuel_cb:,.2f}\n"
            f"- **Utilities Cashback (1%)**: AED {utilities_cb:,.2f}\n"
            f"-----------------------------------------\n"
            f"- **Total Monthly Savings**: **AED {total_monthly_cashback:,.2f}**\n"
            f"- **Total Annual Savings**: **AED {total_annual_cashback:,.2f}**"
        )
    elif "rewards" in card.category or card.id in ["credit-rewards", "debit-touchpoints", "debit-millionaire"] or card.category == "lifestyle" or card.category == "daily spends":
        # TouchPoints standard rate: e.g. 1.5 points per 1 AED spent
        points_per_aed = 1.5
        if card.id == "credit-lulu":
            points_per_aed = 2.0  # LuLu points are higher
        monthly_points = total_monthly_spend * points_per_aed
        annual_points = monthly_points * 12
        
        return (
            f"### Estimated Rewards Summary for {card.title}:\n"
            f"- **Monthly Spending**: AED {total_monthly_spend:,.2f}\n"
            f"- **Earn Rate**: {points_per_aed} Points per AED 1 spent\n"
            f"-----------------------------------------\n"
            f"- **Total Monthly Points**: **{monthly_points:,.0f} Points**\n"
            f"- **Total Annual Points**: **{annual_points:,.0f} Points**"
        )
    else:
        return (
            f"Custom calculation is not configured for {card.title}. However, this card is focused on "
            f"'{card.category.capitalize()}' benefits. Standard transactions will earn base rewards."
        )

def submit_application(card_id: str, name: str, phone_number: str, monthly_salary: float) -> str:
    """
    Simulate submitting an application for a card and generate a mock reference confirmation ID.
    Args:
        card_id (str): The unique ID of the card.
        name (str): The applicant's full name.
        phone_number (str): The applicant's mobile contact number.
        monthly_salary (float): The applicant's monthly salary in AED.
    """
    raw_cards = load_cards()
    cards = normalize_cards(raw_cards)
    card = get_card_by_id(cards, card_id)
    if not card:
        return f"Card with ID '{card_id}' not found."
        
    import random
    app_id = f"ADCB-APP-{random.randint(100000, 999999)}"
    
    return (
        f"### ADCB Credit Card Application Submitted successfully!\n"
        f"- **Reference Application ID**: `{app_id}`\n"
        f"- **Selected Card**: {card.title}\n"
        f"- **Applicant Name**: {name}\n"
        f"- **Contact Number**: {phone_number}\n"
        f"- **Submitted Monthly Salary**: AED {monthly_salary:,.2f}\n\n"
        f"Thank you for choosing ADCB! A banking specialist will call you at your number "
        f"({phone_number}) within 24 hours to collect required documents (Emirates ID, Salary Certificate, Bank Statements)."
    )
