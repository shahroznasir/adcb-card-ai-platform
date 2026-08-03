from typing import List, Dict, Any, Optional
from app.models import Card

def normalize_card(raw: Dict[str, Any]) -> Optional[Card]:
    """
    Normalizes raw card data dictionaries from the ADCB JSON into standard Card objects.
    This handles keys from both our clean fallback and possible live API variations.
    """
    try:
        card_id = raw.get("id") or raw.get("Id") or raw.get("cardId")
        if not card_id:
            # Create a simple slug if ID is missing
            title_text = raw.get("title") or raw.get("name") or "unknown"
            card_id = title_text.lower().replace(" ", "-")
        title = raw.get("title") or raw.get("name") or raw.get("Name") or "ADCB Card"
        card_type = raw.get("cardType") or raw.get("type") or raw.get("card_type") or "credit"
        card_type = card_type.lower()
        if "debit" in card_type:
            card_type = "debit"
        else:
            card_type = "credit"
        category = raw.get("category") or raw.get("cardCategory") or "general"
        category = category.lower().strip()
        benefits = raw.get("benefits") or raw.get("features") or raw.get("benefitList") or []
        if isinstance(benefits, str):
            benefits = [benefits]
        elif not isinstance(benefits, list):
            benefits = [str(benefits)]
        cleaned_benefits = [str(b).strip() for b in benefits if b]
        image_url = raw.get("imageUrl") or raw.get("image_url") or raw.get("image")
        if not image_url:
            image_url = f"/images/{card_id}.png"
            
        min_salary = raw.get("minSalary") or raw.get("min_salary") or raw.get("minimumSalary")
        if min_salary is not None:
            try:
                min_salary = float(str(min_salary).replace(",", "").strip())
            except ValueError:
                min_salary = 5000.0
        else:
            min_salary = 5000.0

        annual_fee = raw.get("annualFee") or raw.get("annual_fee") or "Free for Life"
        
        return Card(
            id=card_id,
            title=title,
            cardType=card_type,
            category=category,
            benefits=cleaned_benefits,
            imageUrl=image_url,
            minSalary=min_salary,
            annualFee=annual_fee
        )
    except Exception as e:
        print(f"Error normalizing card dictionary: {raw}. Error: {str(e)}")
        return None

def normalize_cards(raw_list: List[Dict[str, Any]]) -> List[Card]:
    """Normalizes an entire list of raw card objects."""
    cards = []
    for item in raw_list:
        normalized = normalize_card(item)
        if normalized:
            cards.append(normalized)
    return cards

def get_unique_categories(cards: List[Card]) -> List[str]:
    """Returns a list of all unique categories present in the cards list."""
    return sorted(list(set(c.category for c in cards)))

def filter_by_type(cards: List[Card], card_type: str) -> List[Card]:
    """Filters cards by their type: 'credit' or 'debit'."""
    target = card_type.strip().lower()
    return [c for c in cards if c.card_type == target]

def filter_by_type_and_category(cards: List[Card], card_type: Optional[str] = None, category: Optional[str] = None) -> List[Card]:
    """Filters cards by type, category, or both."""
    result = cards
    if card_type:
        target_type = card_type.strip().lower()
        result = [c for c in result if c.card_type == target_type]
    if category:
        target_cat = category.strip().lower()
        result = [c for c in result if c.category == target_cat]
    return result

def get_card_by_id(cards: List[Card], card_id: str) -> Optional[Card]:
    """Finds and returns a card by its ID (case-insensitive)."""
    target_id = card_id.strip().lower()
    for c in cards:
        if c.id.strip().lower() == target_id:
            return c
    return None
